from django.db import models
from django.urls import reverse


class Producto(models.Model):
    nombre = models.CharField(max_length=120)
    sku = models.CharField(max_length=30, unique=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.nombre} ({self.sku})"

    def get_absolute_url(self):
        return reverse("inventario:producto_detalle", kwargs={"pk": self.pk})

    class Meta:
        ordering = ["nombre"]
        permissions = [
            ("puede_eliminar_producto", "Puede eliminar productos"),
        ]
