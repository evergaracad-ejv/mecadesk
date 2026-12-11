from rest_framework import serializers

from .models import Factura, ItemFactura


class ItemFacturaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemFactura
        fields = [
            "id",
            "factura",
            "descripcion",
            "cantidad",
            "precio_unitario",
            "subtotal",
        ]
        read_only_fields = ["id", "subtotal"]


class FacturaSerializer(serializers.ModelSerializer):
    items = ItemFacturaSerializer(many=True, read_only=True)
    orden_placa = serializers.CharField(source="orden.vehiculo.placa", read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)

    class Meta:
        model = Factura
        fields = [
            "id",
            "orden",
            "orden_placa",
            "numero_factura",
            "subtotal",
            "impuesto",
            "total",
            "estado",
            "estado_display",
            "fecha_emision",
            "items",
        ]
        read_only_fields = [
            "id",
            "orden_placa",
            "subtotal",
            "impuesto",
            "total",
            "estado_display",
            "fecha_emision",
            "items",
        ]