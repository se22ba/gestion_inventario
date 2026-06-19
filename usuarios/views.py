from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.generic import CreateView


class RegistroView(CreateView):
    form_class = UserCreationForm
    template_name = "usuarios/registro.html"
    success_url = reverse_lazy("usuarios:login")


class UsuarioLoginView(LoginView):
    template_name = "usuarios/login.html"


class UsuarioLogoutView(LogoutView):
    pass
