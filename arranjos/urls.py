from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ArranjoViewSet,
    ClienteViewSet,
    EncomendaViewSet,
    FlorViewSet,
    resumo,
)

router = DefaultRouter()
router.register("arranjos", ArranjoViewSet, basename="arranjo")
router.register("flores", FlorViewSet, basename="flor")
router.register("clientes", ClienteViewSet, basename="cliente")
router.register("encomendas", EncomendaViewSet, basename="encomenda")

urlpatterns = [
    # O resumo/ precisa vir ANTES do router, senão "resumo" vira um {id} e dá 404.
    path("arranjos/resumo/", resumo, name="arranjos-resumo"),
    path("", include(router.urls)),
]