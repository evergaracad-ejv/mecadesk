from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MovimientoStockViewSet, RepuestoViewSet

router = DefaultRouter()
router.register(r"repuestos", RepuestoViewSet, basename="repuesto")
router.register(r"movimientos", MovimientoStockViewSet, basename="movimiento")

urlpatterns = [
    path("", include(router.urls)),
]