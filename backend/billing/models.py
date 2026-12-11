from decimal import Decimal
from django.db import models
from workshop.models import OrdenServicio


class Factura(models.Model):
    ESTADO_CHOICES = (
        ("borrador", "Borrador"),
        ("emitida", "Emitida"),
        ("pagada", "Pagada"),
        ("anulada", "Anulada"),
    )

    orden = models.OneToOneField(
        OrdenServicio, on_delete=models.CASCADE, related_name="factura"
    )
    numero_factura = models.CharField(max_length=30, unique=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    impuesto = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default="borrador")
    fecha_emision = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha_emision"]

    def recalcular_totales(self, tasa_impuesto=Decimal("0.16")):
        mano_obra = self.orden.costo_mano_obra or Decimal("0.00")
        items_total = sum((item.subtotal for item in self.items.all()), Decimal("0.00"))
        self.subtotal = mano_obra + items_total
        self.impuesto = (self.subtotal * tasa_impuesto).quantize(Decimal("0.01"))
        self.total = (self.subtotal + self.impuesto).quantize(Decimal("0.01"))
        self.save(update_fields=["subtotal", "impuesto", "total"])

    def __str__(self):
        return f"Factura {self.numero_factura} - Orden #{self.orden.id} ({self.get_estado_display()})"


class ItemFactura(models.Model):
    factura = models.ForeignKey(
        Factura, on_delete=models.CASCADE, related_name="items"
    )
    descripcion = models.CharField(max_length=160)
    cantidad = models.PositiveIntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    def save(self, *args, **kwargs):
        self.subtotal = (Decimal(self.cantidad) * self.precio_unitario).quantize(Decimal("0.01"))
        super().save(*args, **kwargs)
        self.factura.recalcular_totales()

    def __str__(self):
        return f"{self.descripcion} x{self.cantidad}"