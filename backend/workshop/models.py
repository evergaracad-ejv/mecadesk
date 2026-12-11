from django.conf import settings
from django.db import models


class Cliente(models.Model):
    nombre = models.CharField(max_length=120)
    identificacion = models.CharField(max_length=30, unique=True)
    telefono = models.CharField(max_length=25, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    direccion = models.TextField(blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.identificacion})"


class Vehiculo(models.Model):
    cliente = models.ForeignKey(
        Cliente, on_delete=models.CASCADE, related_name="vehiculos"
    )
    placa = models.CharField(max_length=20, unique=True)
    marca = models.CharField(max_length=60)
    modelo = models.CharField(max_length=60)
    anio = models.PositiveIntegerField()
    color = models.CharField(max_length=30, blank=True, null=True)

    class Meta:
        ordering = ["placa"]

    def __str__(self):
        return f"{self.placa} - {self.marca} {self.modelo} ({self.anio})"


class OrdenServicio(models.Model):
    ESTADO_CHOICES = (
        ("pendiente", "Pendiente"),
        ("en_proceso", "En proceso"),
        ("completada", "Completada"),
        ("cancelada", "Cancelada"),
    )

    vehiculo = models.ForeignKey(
        Vehiculo, on_delete=models.CASCADE, related_name="ordenes"
    )
    mecanico = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ordenes_asignadas",
    )
    diagnostico = models.TextField()
    estado = models.CharField(
        max_length=20, choices=ESTADO_CHOICES, default="pendiente"
    )
    costo_mano_obra = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fecha_ingreso = models.DateTimeField(auto_now_add=True)
    fecha_cierre = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-fecha_ingreso"]

    def __str__(self):
        return f"Orden #{self.id} - {self.vehiculo.placa} ({self.get_estado_display()})"