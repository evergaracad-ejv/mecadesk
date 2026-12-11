from django.db import transaction
from rest_framework import serializers, viewsets

from accounts.permissions import RoleReadOnlyOrStaffWrite

from .models import MovimientoStock, Repuesto
from .serializers import MovimientoStockSerializer, RepuestoSerializer


class RepuestoViewSet(viewsets.ModelViewSet):
    queryset = Repuesto.objects.all()
    serializer_class = RepuestoSerializer
    permission_classes = [RoleReadOnlyOrStaffWrite]


class MovimientoStockViewSet(viewsets.ModelViewSet):
    queryset = MovimientoStock.objects.select_related("repuesto").all()
    serializer_class = MovimientoStockSerializer
    permission_classes = [RoleReadOnlyOrStaffWrite]

    def perform_create(self, serializer):
        with transaction.atomic():
            repuesto = serializer.validated_data["repuesto"]
            tipo = serializer.validated_data["tipo"]
            cantidad = serializer.validated_data["cantidad"]

            if tipo == "entrada":
                repuesto.stock_actual += cantidad
            elif tipo == "salida":
                if repuesto.stock_actual < cantidad:
                    raise serializers.ValidationError(
                        {"cantidad": "Stock insuficiente para realizar la salida."}
                    )
                repuesto.stock_actual -= cantidad
            elif tipo == "ajuste":
                repuesto.stock_actual = cantidad

            repuesto.save(update_fields=["stock_actual", "actualizado_en"])
            serializer.save()