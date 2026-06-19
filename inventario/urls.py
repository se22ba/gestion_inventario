from django.urls import path
from . import views

app_name = "inventario"

urlpatterns = [
    path("", views.ProductoListView.as_view(), name="producto_lista"),
    path("<int:pk>/", views.ProductoDetailView.as_view(), name="producto_detalle"),
    path("nuevo/", views.ProductoCreateView.as_view(), name="producto_crear"),
    path("<int:pk>/editar/", views.ProductoUpdateView.as_view(), name="producto_editar"),
    path("<int:pk>/eliminar/", views.ProductoDeleteView.as_view(), name="producto_eliminar"),
]
