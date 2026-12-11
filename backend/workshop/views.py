from rest_framework import viewsets

from accounts.permissions import RoleReadOnlyOrStaffWrite

from .models import Cliente, OrdenServicio, Vehiculo
from .serializers import ClienteSerializer, OrdenServicioSerializer, VehiculoSerializer


class ClienteViewSet(viewsets.ModelViewSet):
    """
    ViewSet REST para gestionar clientes del taller (GET, POST, PUT, PATCH, DELETE).
    Aplica la política de permisos `RoleReadOnlyOrStaffWrite`.
    """
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    permission_classes = [RoleReadOnlyOrStaffWrite]


class VehiculoViewSet(viewsets.ModelViewSet):
    """
    ViewSet REST para gestionar vehículos asociados a clientes.
    Utiliza `select_related("cliente")` para optimizar la consulta SQL y evitar N+1.
    """
    queryset = Vehiculo.objects.select_related("cliente").all()
    serializer_class = VehiculoSerializer
    permission_classes = [RoleReadOnlyOrStaffWrite]


class OrdenServicioViewSet(viewsets.ModelViewSet):
    """
    ViewSet REST para gestionar órdenes de servicio del taller.
    Precarga `vehiculo` y `mecanico` con `select_related` y admite filtrado
    opcional por parámetros de consulta (`?estado=...` y `?vehiculo=...`).
    """
    queryset = OrdenServicio.objects.select_related("vehiculo", "mecanico").all()
    serializer_class = OrdenServicioSerializer
    permission_classes = [RoleReadOnlyOrStaffWrite]

    def get_queryset(self):
        """Filtra las órdenes por `estado` o `vehiculo` si se envían en la URL."""
        queryset = super().get_queryset()
        estado = self.request.query_params.get("estado")
        vehiculo_id = self.request.query_params.get("vehiculo")
        if estado:
            queryset = queryset.filter(estado=estado)
        if vehiculo_id:
            queryset = queryset.filter(vehiculo_id=vehiculo_id)
        return queryset