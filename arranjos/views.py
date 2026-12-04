from django.shortcuts import render

# Create your views here.
from django.db.models import Sum
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Arranjo
from .serializers import ArranjoSerializer


class ArranjoViewSet(viewsets.ModelViewSet):
    queryset = Arranjo.objects.all()
    serializer_class = ArranjoSerializer

    def get_queryset(self):
        queryset = Arranjo.objects.all()
        ocasiao = self.request.query_params.get("ocasiao")
        disponivel = self.request.query_params.get("disponivel")

        if ocasiao:
            queryset = queryset.filter(ocasiao=ocasiao)

        # Pegadinha: bool("false") é True, então comparamos o texto.
        if disponivel is not None:
            if disponivel.lower() == "true":
                queryset = queryset.filter(disponivel=True)
            elif disponivel.lower() == "false":
                queryset = queryset.filter(disponivel=False)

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