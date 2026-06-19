from django import forms
from .models import Producto


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ["nombre", "sku", "precio", "stock", "activo"]


ESTADO_CHOICES = [
    ("", "Todos"),
    ("activo", "Activos"),
    ("inactivo", "Inactivos"),
]


class ProductoBusquedaForm(forms.Form):
    nombre = forms.CharField(required=False, label="Nombre")
    sku = forms.CharField(required=False, label="SKU")
    estado = forms.ChoiceField(required=False, choices=ESTADO_CHOICES, label="Estado")
