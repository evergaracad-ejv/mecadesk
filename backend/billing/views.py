from rest_framework import viewsets

from accounts.permissions import RoleReadOnlyOrStaffWrite

from .models import Factura, ItemFactura
from .serializers import FacturaSerializer, ItemFacturaSerializer


class FacturaViewSet(viewsets.ModelViewSet):
    queryset = Factura.objects.select_related("orden", "orden__vehiculo").prefetch_related("items").all()
    serializer_class = FacturaSerializer
    permission_classes = [RoleReadOnlyOrStaffWrite]

    def perform_create(self, serializer):
        factura = serializer.save()
        factura.recalcular_totales()


class ItemFacturaViewSet(viewsets.ModelViewSet):
    queryset = ItemFactura.objects.select_related("factura").all()
    serializer_class = ItemFacturaSerializer
    permission_classes = [RoleReadOnlyOrStaffWrite]