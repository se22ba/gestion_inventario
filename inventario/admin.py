from django.contrib import admin
from .models import Producto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "sku", "precio", "stock", "activo", "fecha_actualizacion")
    list_filter = ("activo",)
    search_fields = ("nombre", "sku")
    ordering = ("nombre",)
    fieldsets = (
        ("Información general", {
            "fields": ("nombre", "sku", "activo"),
        }),
        ("Inventario y precio", {
            "fields": ("precio", "stock"),
        }),
        ("Auditoría", {
            "fields": ("fecha_creacion", "fecha_actualizacion"),
        }),
    )
    readonly_fields = ("fecha_creacion", "fecha_actualizacion")
