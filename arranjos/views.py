from django.db.models import ProtectedError, Sum
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Arranjo, Cliente, Encomenda, Flor
from .serializers import (
    ArranjoSerializer,
    ClienteSerializer,
    EncomendaSerializer,
    FlorSerializer,
)


def ler_id_da_url(request, nome):
    """Lê um id da query string. Texto que não é número vira 400 (e não 500)."""
    valor = request.query_params.get(nome)
    if valor is None or valor == "":
        return None
    if not valor.isdigit():
        raise ValidationError({nome: "Informe um id numérico."})
    return int(valor)


class ExclusaoProtegidaMixin:
    """Trata o ProtectedError (on_delete=PROTECT) devolvendo 409 em vez de 500."""

    nome_do_recurso = "registro"

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"erro": f"Não é possível excluir: este {self.nome_do_recurso} "
                         "está em uso por outros registros."},
                status=status.HTTP_409_CONFLICT,
            )


class ClienteViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    nome_do_recurso = "cliente"


class FlorViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    queryset = Flor.objects.all()
    serializer_class = FlorSerializer
    nome_do_recurso = "flor"


class ArranjoViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    queryset = Arranjo.objects.all()
    serializer_class = ArranjoSerializer
    nome_do_recurso = "arranjo"

    def get_queryset(self):
        queryset = Arranjo.objects.select_related("flor")
        ocasiao = self.request.query_params.get("ocasiao")
        disponivel = self.request.query_params.get("disponivel")
        flor = ler_id_da_url(self.request, "flor")

        if ocasiao:
            queryset = queryset.filter(ocasiao=ocasiao)

        # Pegadinha: bool("false") é True, então comparamos o texto.
        if disponivel is not None:
            if disponivel.lower() == "true":
                queryset = queryset.filter(disponivel=True)
            elif disponivel.lower() == "false":
                queryset = queryset.filter(disponivel=False)

        # Filtro pelo relacionamento: GET /api/arranjos/?flor=1
        if flor is not None:
            queryset = queryset.filter(flor_id=flor)

        return queryset

    @action(detail=True, methods=["post"])
    def encomendar(self, request, pk=None):
        arranjo = self.get_object()

        if arranjo.estoque <= 0 or not arranjo.disponivel:
            return Response(
                {"erro": "Arranjo sem estoque disponível para encomenda."},
                status=status.HTTP_409_CONFLICT,
            )

        arranjo.estoque -= 1
        if arranjo.estoque == 0:
            arranjo.disponivel = False
        arranjo.save()

        return Response(self.get_serializer(arranjo).data, status=status.HTTP_200_OK)


class EncomendaViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    queryset = Encomenda.objects.all()
    serializer_class = EncomendaSerializer
    nome_do_recurso = "encomenda"

    def get_queryset(self):
        queryset = Encomenda.objects.select_related("cliente", "arranjo")
        cliente = ler_id_da_url(self.request, "cliente")
        arranjo = ler_id_da_url(self.request, "arranjo")
        status_param = self.request.query_params.get("status")

        if cliente is not None:
            queryset = queryset.filter(cliente_id=cliente)
        if arranjo is not None:
            queryset = queryset.filter(arranjo_id=arranjo)
        if status_param:
            queryset = queryset.filter(status=status_param)

        return queryset


@api_view(["GET"])
def resumo(request):
    total = Arranjo.objects.count()
    disponiveis = Arranjo.objects.filter(disponivel=True).count()
    estoque_total = Arranjo.objects.aggregate(total=Sum("estoque"))["total"] or 0
    return Response({
        "total_arranjos": total,
        "disponiveis": disponiveis,
        "indisponiveis": total - disponiveis,
        "estoque_total": estoque_total,
    })