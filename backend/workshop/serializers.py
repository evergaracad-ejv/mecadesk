from rest_framework import serializers

from .models import Cliente, OrdenServicio, Vehiculo


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = [
            "id",
            "nombre",
            "identificacion",
            "telefono",
            "email",
            "direccion",
            "creado_en",
        ]
        read_only_fields = ["id", "creado_en"]


class VehiculoSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source="cliente.nombre", read_only=True)

    class Meta:
        model = Vehiculo
        fields = [
            "id",
            "cliente",
            "cliente_nombre",
            "placa",
            "marca",
            "modelo",
            "anio",
            "color",
        ]
        read_only_fields = ["id", "cliente_nombre"]


class OrdenServicioSerializer(serializers.ModelSerializer):
    vehiculo_placa = serializers.CharField(source="vehiculo.placa", read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)
    mecanico_nombre = serializers.CharField(
        source="mecanico.username", read_only=True, default=None
    )

    class Meta:
        model = OrdenServicio
        fields = [
            "id",
            "vehiculo",
            "vehiculo_placa",
            "mecanico",
            "mecanico_nombre",
            "diagnostico",
            "estado",
            "estado_display",
            "costo_mano_obra",
            "fecha_ingreso",
            "fecha_cierre",
        ]
        read_only_fields = ["id", "vehiculo_placa", "estado_display", "mecanico_nombre", "fecha_ingreso"]

    def validate_costo_mano_obra(self, value):
        if value < 0:
            raise serializers.ValidationError("El costo de mano de obra no puede ser negativo.")
        return value