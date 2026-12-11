from rest_framework import serializers

from .models import MovimientoStock, Repuesto


class RepuestoSerializer(serializers.ModelSerializer):
    bajo_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Repuesto
        fields = [
            "id",
            "codigo",
            "nombre",
            "descripcion",
            "stock_actual",
            "stock_minimo",
            "bajo_stock",
            "precio_unitario",
            "actualizado_en",
        ]
        read_only_fields = ["id", "bajo_stock", "actualizado_en"]

    def validate_precio_unitario(self, value):
        if value < 0:
            raise serializers.ValidationError("El precio unitario no puede ser negativo.")
        return value


class MovimientoStockSerializer(serializers.ModelSerializer):
    repuesto_codigo = serializers.CharField(source="repuesto.codigo", read_only=True)
    repuesto_nombre = serializers.CharField(source="repuesto.nombre", read_only=True)

    class Meta:
        model = MovimientoStock
        fields = [
            "id",
            "repuesto",
            "repuesto_codigo",
            "repuesto_nombre",
            "tipo",
            "cantidad",
            "observacion",
            "creado_en",
        ]
        read_only_fields = ["id", "repuesto_codigo", "repuesto_nombre", "creado_en"]

    def validate_cantidad(self, value):
        if value <= 0:
            raise serializers.ValidationError("La cantidad debe ser mayor que cero.")
        return value