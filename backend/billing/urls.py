from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FacturaViewSet, ItemFacturaViewSet

router = DefaultRouter()
router.register(r"facturas", FacturaViewSet, basename="factura")
router.register(r"items", ItemFacturaViewSet, basename="item-factura")

urlpatterns = [
    path("", include(router.urls)),
]