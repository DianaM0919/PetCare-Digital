from django.urls import path

from . import views

urlpatterns = [
    path("", views.panel, name="panel"),
    # mascotas
    path("mascotas/", views.mascota_lista, name="mascota_lista"),
    path("mascotas/nueva/", views.mascota_nueva, name="mascota_nueva"),
    path("mascotas/<int:pk>/", views.mascota_detalle, name="mascota_detalle"),
    path("mascotas/<int:pk>/editar/", views.mascota_editar, name="mascota_editar"),
    path("mascotas/<int:pk>/eliminar/", views.mascota_eliminar, name="mascota_eliminar"),
    # vacunas
    path("mascotas/<int:mascota_pk>/vacunas/nueva/", views.registro_nuevo, {"tipo": "vacuna"}, name="vacuna_nueva"),
    path("vacunas/<int:pk>/editar/", views.registro_editar, {"tipo": "vacuna"}, name="vacuna_editar"),
    path("vacunas/<int:pk>/eliminar/", views.registro_eliminar, {"tipo": "vacuna"}, name="vacuna_eliminar"),
    # desparasitaciones
    path("mascotas/<int:mascota_pk>/desparasitaciones/nueva/", views.registro_nuevo, {"tipo": "desparasitacion"}, name="desparasitacion_nueva"),
    path("desparasitaciones/<int:pk>/editar/", views.registro_editar, {"tipo": "desparasitacion"}, name="desparasitacion_editar"),
    path("desparasitaciones/<int:pk>/eliminar/", views.registro_eliminar, {"tipo": "desparasitacion"}, name="desparasitacion_eliminar"),
    # citas
    path("citas/", views.citas, name="citas"),
    path("mascotas/<int:mascota_pk>/citas/nueva/", views.registro_nuevo, {"tipo": "cita"}, name="cita_nueva"),
    path("citas/<int:pk>/editar/", views.registro_editar, {"tipo": "cita"}, name="cita_editar"),
    path("citas/<int:pk>/cancelar/", views.cita_cancelar, name="cita_cancelar"),
    path("citas/<int:pk>/completar/", views.cita_completar, name="cita_completar"),
    # administración
    path("administracion/usuarios/", views.admin_usuarios, name="admin_usuarios"),
    path("administracion/usuarios/<int:pk>/alternar/", views.admin_usuario_alternar, name="admin_usuario_alternar"),
]
