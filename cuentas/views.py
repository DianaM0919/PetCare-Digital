from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from .forms import LoginForm, RegistroForm


class IniciarSesion(LoginView):
    authentication_form = LoginForm
    template_name = "cuentas/login.html"
    redirect_authenticated_user = True


def registro(request):
    if request.user.is_authenticated:
        return redirect("panel")
    formulario = RegistroForm(request.POST or None)
    if request.method == "POST" and formulario.is_valid():
        usuario = formulario.save()
        login(request, usuario, backend="cuentas.backends.CorreoBackend")
        messages.success(request, "Su cuenta fue creada. ¡Bienvenido a PetCare Digital!")
        return redirect("panel")
    return render(request, "cuentas/registro.html", {"form": formulario})
