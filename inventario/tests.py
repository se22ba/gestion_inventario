from django.contrib.auth.models import User, Permission
from django.test import TestCase
from django.urls import reverse
from .models import Producto
from .forms import ProductoForm


class ProductoModelTest(TestCase):
    def test_str_incluye_nombre_y_sku(self):
        producto = Producto.objects.create(nombre="Mouse", sku="MOU-001", precio=1000, stock=5)
        self.assertEqual(str(producto), "Mouse (MOU-001)")


class ProductoFormTest(TestCase):
    def test_form_valido_con_datos_correctos(self):
        form = ProductoForm(data={
            "nombre": "Teclado",
            "sku": "TEC-100",
            "precio": "10000.00",
            "stock": 5,
            "activo": True,
        })
        self.assertTrue(form.is_valid())

    def test_form_invalido_sin_sku(self):
        form = ProductoForm(data={
            "nombre": "Teclado",
            "sku": "",
            "precio": "10000.00",
            "stock": 5,
        })
        self.assertFalse(form.is_valid())
        self.assertIn("sku", form.errors)


class ProductoListViewTest(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(username="tester", password="Tester123")
        Producto.objects.create(nombre="Teclado mecánico", sku="TEC-001", precio=1000, stock=5, activo=True)
        Producto.objects.create(nombre="Mouse inalámbrico", sku="MOU-002", precio=500, stock=10, activo=False)

    def test_redirige_a_login_si_no_autenticado(self):
        response = self.client.get(reverse("inventario:producto_lista"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/usuarios/login/", response.url)

    def test_lista_visible_para_usuario_autenticado(self):
        self.client.login(username="tester", password="Tester123")
        response = self.client.get(reverse("inventario:producto_lista"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Teclado mecánico")
        self.assertContains(response, "Mouse inalámbrico")

    def test_busqueda_por_nombre_filtra_resultados(self):
        self.client.login(username="tester", password="Tester123")
        response = self.client.get(reverse("inventario:producto_lista"), {"nombre": "teclado"})
        self.assertContains(response, "Teclado mecánico")
        self.assertNotContains(response, "Mouse inalámbrico")

    def test_busqueda_por_estado_inactivo(self):
        self.client.login(username="tester", password="Tester123")
        response = self.client.get(reverse("inventario:producto_lista"), {"estado": "inactivo"})
        self.assertContains(response, "Mouse inalámbrico")
        self.assertNotContains(response, "Teclado mecánico")


class ProductoDeleteViewTest(TestCase):
    def setUp(self):
        self.producto = Producto.objects.create(nombre="Webcam", sku="WEB-100", precio=2000, stock=3)
        self.usuario_sin_permiso = User.objects.create_user(username="operador", password="Operador123")
        self.usuario_con_permiso = User.objects.create_user(username="supervisor", password="Supervisor123")
        permiso = Permission.objects.get(codename="puede_eliminar_producto")
        self.usuario_con_permiso.user_permissions.add(permiso)

    def test_usuario_sin_permiso_no_puede_eliminar(self):
        self.client.login(username="operador", password="Operador123")
        url = reverse("inventario:producto_eliminar", kwargs={"pk": self.producto.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk).exists())

    def test_usuario_con_permiso_puede_eliminar(self):
        self.client.login(username="supervisor", password="Supervisor123")
        url = reverse("inventario:producto_eliminar", kwargs={"pk": self.producto.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Producto.objects.filter(pk=self.producto.pk).exists())


class ProductoCRUDTest(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(username="tester", password="Tester123")
        self.client.login(username="tester", password="Tester123")

    def test_crear_producto(self):
        url = reverse("inventario:producto_crear")
        response = self.client.post(url, {
            "nombre": "Monitor",
            "sku": "MON-200",
            "precio": "50000.00",
            "stock": 4,
            "activo": True,
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Producto.objects.filter(sku="MON-200").exists())

    def test_editar_producto(self):
        producto = Producto.objects.create(nombre="Monitor", sku="MON-201", precio=50000, stock=4)
        url = reverse("inventario:producto_editar", kwargs={"pk": producto.pk})
        response = self.client.post(url, {
            "nombre": "Monitor 24''",
            "sku": "MON-201",
            "precio": "55000.00",
            "stock": 3,
            "activo": True,
        })
        self.assertEqual(response.status_code, 302)
        producto.refresh_from_db()
        self.assertEqual(producto.nombre, "Monitor 24''")
        self.assertEqual(producto.stock, 3)
