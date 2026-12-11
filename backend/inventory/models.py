from django.db import models


class Repuesto(models.Model):
    codigo = models.CharField(max_length=40, unique=True)
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True, null=True)
    stock_actual = models.PositiveIntegerField(default=0)
    stock_minimo = models.PositiveIntegerField(default=5)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["nombre"]

    @property
    def bajo_stock(self):
        return self.stock_actual <= self.stock_minimo

    def __str__(self):
        return f"{self.codigo} - {self.nombre} ({self.stock_actual} und.)"


class MovimientoStock(models.Model):
    TIPO_CHOICES = (
        ("entrada", "Entrada / Compra"),
        ("salida", "Salida / Consumo"),
        ("ajuste", "Ajuste de inventario"),
    )

    repuesto = models.ForeignKey(
        Repuesto, on_delete=models.CASCADE, related_name="movimientos"
    )
    tipo = models.CharField(max_length=15, choices=TIPO_CHOICES)
    cantidad = models.PositiveIntegerField()
    observacion = models.CharField(max_length=200, blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado_en"]

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.repuesto.codigo} ({self.cantidad})"