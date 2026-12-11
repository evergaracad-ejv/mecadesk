from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ClienteViewSet, OrdenServicioViewSet, VehiculoViewSet

router = DefaultRouter()
router.register(r"clientes", ClienteViewSet, basename="cliente")
router.register(r"vehiculos", VehiculoViewSet, basename="vehiculo")
router.register(r"ordenes", OrdenServicioViewSet, basename="orden")

urlpatterns = [
    path("", include(router.urls)),
]