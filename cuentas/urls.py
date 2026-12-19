from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("entrar/", views.IniciarSesion.as_view(), name="login"),
    path("salir/", LogoutView.as_view(), name="logout"),
]
