from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import Producto
from .forms import ProductoForm, ProductoBusquedaForm


class ProductoListView(LoginRequiredMixin, ListView):
    model = Producto
    template_name = "inventario/producto_lista.html"
    context_object_name = "productos"
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        self.form_busqueda = ProductoBusquedaForm(self.request.GET or None)

        if self.form_busqueda.is_valid():
            nombre = self.form_busqueda.cleaned_data.get("nombre")
            sku = self.form_busqueda.cleaned_data.get("sku")
            estado = self.form_busqueda.cleaned_data.get("estado")

            if nombre:
                queryset = queryset.filter(nombre__icontains=nombre)
            if sku:
                queryset = queryset.filter(sku__icontains=sku)
            if estado == "activo":
                queryset = queryset.filter(activo=True)
            elif estado == "inactivo":
                queryset = queryset.filter(activo=False)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_busqueda"] = self.form_busqueda
        return context


class ProductoDetailView(LoginRequiredMixin, DetailView):
    model = Producto
    template_name = "inventario/producto_detalle.html"
    context_object_name = "producto"


class ProductoCreateView(LoginRequiredMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = "inventario/producto_form.html"


class ProductoUpdateView(LoginRequiredMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    template_name = "inventario/producto_form.html"


class ProductoDeleteView(PermissionRequiredMixin, LoginRequiredMixin, DeleteView):
    model = Producto
    template_name = "inventario/producto_confirmar_borrado.html"
    success_url = reverse_lazy("inventario:producto_lista")
    permission_required = "inventario.puede_eliminar_producto"
