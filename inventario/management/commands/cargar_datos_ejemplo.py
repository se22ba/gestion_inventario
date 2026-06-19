from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from inventario.models import Producto


class Command(BaseCommand):
    help = "Carga productos de ejemplo y configura el grupo Supervisores"

    def handle(self, *args, **options):
        productos = [
            {"nombre": "Teclado mecánico", "sku": "TEC-001", "precio": 45000.00, "stock": 15, "activo": True},
            {"nombre": "Mouse inalámbrico", "sku": "MOU-002", "precio": 18500.50, "stock": 32, "activo": True},
            {"nombre": "Monitor 24'' IPS", "sku": "MON-003", "precio": 210000.00, "stock": 8, "activo": False},
            {"nombre": "Webcam Full HD", "sku": "WEB-004", "precio": 32000.00, "stock": 20, "activo": True},
            {"nombre": "Auriculares Bluetooth", "sku": "AUR-005", "precio": 27500.00, "stock": 0, "activo": False},
        ]

        creados = 0
        for datos in productos:
            _, fue_creado = Producto.objects.get_or_create(sku=datos["sku"], defaults=datos)
            if fue_creado:
                creados += 1

        self.stdout.write(self.style.SUCCESS(f"Productos creados: {creados} (de {len(productos)} en la lista)"))

        grupo, _ = Group.objects.get_or_create(name="Supervisores")
        permiso = Permission.objects.get(codename="puede_eliminar_producto")
        grupo.permissions.add(permiso)

        self.stdout.write(self.style.SUCCESS("Grupo 'Supervisores' configurado con permiso 'puede_eliminar_producto'"))
