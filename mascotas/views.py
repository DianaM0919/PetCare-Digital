from datetime import time, timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CitaForm, CompletarCitaForm, DesparasitacionForm, MascotaForm, VacunaForm
from .models import Cita, Desparasitacion, Mascota, Vacuna

User = get_user_model()


# ---------------------------------------------------------------- utilidades
def solo_administrador(vista):
    """Deja pasar solo a usuarios con rol administrador (is_staff)."""

    @login_required
    def envoltura(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied("No tiene permiso para acceder a esta página")
        return vista(request, *args, **kwargs)

    return envoltura


def mascota_del_usuario(request, pk):
    """Devuelve la mascota solo si es del usuario con sesión. Si es de otra persona, error 403."""
    mascota = get_object_or_404(Mascota, pk=pk)
    if mascota.propietario_id != request.user.id:
        raise PermissionDenied("No tiene permiso para ver esta mascota")
    return mascota


# Configuración de los tres registros que cuelgan de una mascota.
REGISTROS = {
    "vacuna": {"modelo": Vacuna, "form": VacunaForm, "nombre": "vacuna", "destino": "mascota_detalle"},
    "desparasitacion": {
        "modelo": Desparasitacion,
        "form": DesparasitacionForm,
        "nombre": "desparasitación",
        "destino": "mascota_detalle",
    },
    "cita": {"modelo": Cita, "form": CitaForm, "nombre": "cita", "destino": "citas"},
}


def registro_del_usuario(request, tipo, pk):
    modelo = REGISTROS[tipo]["modelo"]
    registro = get_object_or_404(modelo.objects.select_related("mascota"), pk=pk)
    if registro.mascota.propietario_id != request.user.id:
        raise PermissionDenied("No tiene permiso para ver este registro")
    return registro


def volver(tipo, mascota):
    destino = REGISTROS[tipo]["destino"]
    return redirect(destino, pk=mascota.pk) if destino == "mascota_detalle" else redirect(destino)


# ---------------------------------------------------------------- panel
def construir_recordatorios(usuario):
    """Reúne lo que vence en los próximos 30 días y lo que ya venció sin renovarse (HU10)."""
    ahora = timezone.now()
    hoy = timezone.localdate()
    limite = hoy + timedelta(days=30)
    items = []

    for v in Vacuna.objects.filter(
        mascota__propietario=usuario, fecha_proxima__isnull=False, fecha_proxima__lte=limite
    ).select_related("mascota"):
        vencida = v.fecha_proxima < hoy
        # Si ya se registró una dosis más reciente de la misma vacuna, no se muestra como pendiente.
        if vencida and Vacuna.objects.filter(
            mascota=v.mascota, nombre__iexact=v.nombre, fecha_aplicacion__gt=v.fecha_aplicacion
        ).exists():
            continue
        items.append({"tipo": "Vacuna", "mascota": v.mascota, "detalle": v.nombre, "fecha": v.fecha_proxima, "hora": None, "vencido": vencida})

    for d in Desparasitacion.objects.filter(
        mascota__propietario=usuario, fecha_proxima__isnull=False, fecha_proxima__lte=limite
    ).select_related("mascota"):
        vencida = d.fecha_proxima < hoy
        if vencida and Desparasitacion.objects.filter(
            mascota=d.mascota, tipo=d.tipo, fecha_aplicacion__gt=d.fecha_aplicacion
        ).exists():
            continue
        items.append({"tipo": "Desparasitación", "mascota": d.mascota, "detalle": f"{d.get_tipo_display()}: {d.producto}", "fecha": d.fecha_proxima, "hora": None, "vencido": vencida})

    for c in Cita.objects.filter(
        mascota__propietario=usuario, estado="programada", fecha_hora__lte=ahora + timedelta(days=30)
    ).select_related("mascota"):
        local = timezone.localtime(c.fecha_hora)
        items.append({"tipo": "Cita", "mascota": c.mascota, "detalle": c.motivo, "fecha": local.date(), "hora": local.time(), "vencido": c.fecha_hora < ahora})

    items.sort(key=lambda i: (i["fecha"], i["hora"] or time.min))
    return items


@login_required
def panel(request):
    return render(
        request,
        "mascotas/panel.html",
        {"recordatorios": construir_recordatorios(request.user), "total_mascotas": request.user.mascotas.count()},
    )


# ---------------------------------------------------------------- mascotas
@login_required
def mascota_lista(request):
    return render(request, "mascotas/mascota_lista.html", {"mascotas": request.user.mascotas.all()})


@login_required
def mascota_nueva(request):
    formulario = MascotaForm(request.POST or None)
    if request.method == "POST" and formulario.is_valid():
        mascota = formulario.save(commit=False)
        mascota.propietario = request.user
        mascota.save()
        messages.success(request, f"{mascota.nombre} quedó registrada.")
        return redirect("mascota_lista")
    return render(request, "mascotas/formulario.html", {"form": formulario, "titulo": "Registrar mascota", "boton": "Guardar mascota", "cancelar": "mascota_lista"})


@login_required
def mascota_detalle(request, pk):
    """Carné digital: datos de la mascota con sus vacunas y desparasitaciones."""
    mascota = mascota_del_usuario(request, pk)
    return render(
        request,
        "mascotas/mascota_detalle.html",
        {
            "mascota": mascota,
            "vacunas": mascota.vacunas.all(),
            "desparasitaciones": mascota.desparasitaciones.all(),
            "citas": mascota.citas.exclude(estado="cancelada"),
        },
    )


@login_required
def mascota_editar(request, pk):
    mascota = mascota_del_usuario(request, pk)
    formulario = MascotaForm(request.POST or None, instance=mascota)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "Los cambios se guardaron.")
        return redirect("mascota_detalle", pk=mascota.pk)
    return render(request, "mascotas/formulario.html", {"form": formulario, "titulo": f"Editar a {mascota.nombre}", "boton": "Guardar cambios", "cancelar": "mascota_lista"})


@login_required
def mascota_eliminar(request, pk):
    mascota = mascota_del_usuario(request, pk)
    if request.method == "POST":
        nombre = mascota.nombre
        mascota.delete()
        messages.success(request, f"{nombre} fue eliminada.")
        return redirect("mascota_lista")
    return render(
        request,
        "mascotas/confirmar.html",
        {"pregunta": f"¿Seguro que desea eliminar a {mascota.nombre}? Se borrarán también sus vacunas, desparasitaciones y citas.", "boton": "Sí, eliminar", "cancelar": "mascota_detalle", "cancelar_pk": mascota.pk},
    )


# ------------------------------------------- vacunas, desparasitaciones y citas
@login_required
def registro_nuevo(request, mascota_pk, tipo):
    config = REGISTROS[tipo]
    mascota = mascota_del_usuario(request, mascota_pk)
    formulario = config["form"](request.POST or None)
    if request.method == "POST" and formulario.is_valid():
        registro = formulario.save(commit=False)
        registro.mascota = mascota
        registro.save()
        messages.success(request, "La desparasitación quedó guardada." if tipo == "desparasitacion" else f"La {config['nombre']} quedó guardada.")
        return volver(tipo, mascota)
    return render(request, "mascotas/formulario.html", {"form": formulario, "titulo": f"Nueva {config['nombre']} de {mascota.nombre}", "boton": "Guardar", "cancelar": "mascota_detalle", "cancelar_pk": mascota.pk})


@login_required
def registro_editar(request, pk, tipo):
    config = REGISTROS[tipo]
    registro = registro_del_usuario(request, tipo, pk)
    formulario = config["form"](request.POST or None, instance=registro)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "Los cambios se guardaron.")
        return volver(tipo, registro.mascota)
    return render(request, "mascotas/formulario.html", {"form": formulario, "titulo": f"Editar {config['nombre']} de {registro.mascota.nombre}", "boton": "Guardar cambios", "cancelar": "mascota_detalle", "cancelar_pk": registro.mascota.pk})


@login_required
def registro_eliminar(request, pk, tipo):
    config = REGISTROS[tipo]
    registro = registro_del_usuario(request, tipo, pk)
    mascota = registro.mascota
    if request.method == "POST":
        registro.delete()
        messages.success(request, "El registro fue eliminado.")
        return volver(tipo, mascota)
    return render(request, "mascotas/confirmar.html", {"pregunta": f"¿Seguro que desea eliminar esta {config['nombre']} de {mascota.nombre}?", "boton": "Sí, eliminar", "cancelar": "mascota_detalle", "cancelar_pk": mascota.pk})


# ---------------------------------------------------------------- citas
@login_required
def citas(request):
    ahora = timezone.now()
    propias = Cita.objects.filter(mascota__propietario=request.user).select_related("mascota")
    return render(
        request,
        "mascotas/citas.html",
        {
            "proximas": propias.filter(estado="programada", fecha_hora__gte=ahora),
            "por_resolver": propias.filter(estado="programada", fecha_hora__lt=ahora),
            "historial": propias.exclude(estado="programada").order_by("-fecha_hora"),
        },
    )


@login_required
def cita_cancelar(request, pk):
    cita = registro_del_usuario(request, "cita", pk)
    if request.method == "POST":
        cita.estado = "cancelada"
        cita.save(update_fields=["estado"])
        messages.success(request, "La cita fue cancelada.")
        return redirect("citas")
    return render(request, "mascotas/confirmar.html", {"pregunta": f"¿Seguro que desea cancelar la cita «{cita.motivo}» de {cita.mascota.nombre}?", "boton": "Sí, cancelar la cita", "cancelar": "citas"})


@login_required
def cita_completar(request, pk):
    """Flujo transaccional: marcar la cita como realizada y, si se aplicó una vacuna, registrarla.

    Las dos operaciones van dentro de transaction.atomic(): o se guardan las dos o no se guarda ninguna.
    """
    cita = registro_del_usuario(request, "cita", pk)
    formulario = CompletarCitaForm(request.POST or None)
    if request.method == "POST" and formulario.is_valid():
        datos = formulario.cleaned_data
        with transaction.atomic():
            cita.estado = "realizada"
            cita.save(update_fields=["estado"])
            if datos["vacuna_nombre"]:
                Vacuna.objects.create(
                    mascota=cita.mascota,
                    nombre=datos["vacuna_nombre"],
                    fecha_aplicacion=timezone.localdate(),
                    fecha_proxima=datos["vacuna_proxima"],
                    observaciones=datos["observaciones"],
                )
        messages.success(request, "La cita quedó como realizada.")
        return redirect("citas")
    return render(request, "mascotas/formulario.html", {"form": formulario, "titulo": f"Completar cita: {cita.motivo}", "boton": "Marcar como realizada", "cancelar": "citas"})


# ---------------------------------------------------------------- administración
@solo_administrador
def admin_usuarios(request):
    return render(request, "administracion/usuarios.html", {"usuarios": User.objects.order_by("date_joined")})


@solo_administrador
@require_POST
def admin_usuario_alternar(request, pk):
    usuario = get_object_or_404(User, pk=pk)
    if usuario.pk == request.user.pk:
        messages.error(request, "No puede deshabilitar su propia cuenta.")
    else:
        usuario.is_active = not usuario.is_active
        usuario.save(update_fields=["is_active"])
        estado = "habilitada" if usuario.is_active else "deshabilitada"
        messages.success(request, f"La cuenta de {usuario.first_name or usuario.username} quedó {estado}.")
    return redirect("admin_usuarios")
