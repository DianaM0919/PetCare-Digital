from datetime import timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Cita, Desparasitacion, Mascota, Vacuna

User = get_user_model()
CLAVE = "Prueba2026*"


def crear_usuario(correo, nombre="Usuario", staff=False, activo=True):
    return User.objects.create_user(
        username=correo, email=correo, password=CLAVE, first_name=nombre, is_staff=staff, is_active=activo
    )


def crear_mascota(usuario, nombre="Luna"):
    return Mascota.objects.create(propietario=usuario, nombre=nombre, especie="perro", sexo="hembra")


class CuentasTests(TestCase):
    def test_cp01_registro_valido(self):
        r = self.client.post(reverse("registro"), {"nombre": "Marta", "correo": "marta@correo.com", "password1": CLAVE, "password2": CLAVE})
        self.assertRedirects(r, reverse("panel"))
        u = User.objects.get(email="marta@correo.com")
        self.assertNotEqual(u.password, CLAVE)
        self.assertTrue(u.password.startswith("pbkdf2_"))
        self.assertFalse(u.is_staff)

    def test_cp02_correo_repetido(self):
        crear_usuario("marta@correo.com")
        r = self.client.post(reverse("registro"), {"nombre": "Otra", "correo": "marta@correo.com", "password1": CLAVE, "password2": CLAVE})
        self.assertContains(r, "Correo ya registrado")
        self.assertEqual(User.objects.count(), 1)

    def test_cp03_contrasena_corta(self):
        r = self.client.post(reverse("registro"), {"nombre": "Ana", "correo": "ana@correo.com", "password1": "abc12", "password2": "abc12"})
        self.assertContains(r, "mínimo 8 caracteres")
        self.assertFalse(User.objects.filter(email="ana@correo.com").exists())

    def test_cp04_login_correcto(self):
        crear_usuario("luis@correo.com")
        r = self.client.post(reverse("login"), {"username": "luis@correo.com", "password": CLAVE})
        self.assertRedirects(r, reverse("panel"))

    def test_cp05_login_incorrecto(self):
        crear_usuario("luis@correo.com")
        r = self.client.post(reverse("login"), {"username": "luis@correo.com", "password": "mala"})
        self.assertContains(r, "Correo o contraseña incorrectos")

    def test_cp06_usuario_deshabilitado(self):
        crear_usuario("luis@correo.com", activo=False)
        r = self.client.post(reverse("login"), {"username": "luis@correo.com", "password": CLAVE})
        self.assertContains(r, "Su cuenta está deshabilitada")

    def test_cp07_rutas_protegidas_sin_sesion(self):
        for nombre in ["panel", "mascota_lista", "mascota_nueva", "citas", "admin_usuarios"]:
            r = self.client.get(reverse(nombre))
            self.assertEqual(r.status_code, 302, nombre)
            self.assertIn(reverse("login"), r["Location"])


class MascotasTests(TestCase):
    def setUp(self):
        self.u = crear_usuario("dueno@correo.com", "Dueño")
        self.client.login(username="dueno@correo.com", password=CLAVE)

    def test_cp08_crear_mascota(self):
        r = self.client.post(reverse("mascota_nueva"), {"nombre": "Fito", "especie": "gato", "sexo": "macho", "raza": "", "fecha_nacimiento": "2020-05-10"})
        self.assertRedirects(r, reverse("mascota_lista"))
        self.assertEqual(self.u.mascotas.get().nombre, "Fito")

    def test_cp09_mascota_sin_nombre(self):
        r = self.client.post(reverse("mascota_nueva"), {"nombre": "", "especie": "gato", "sexo": "macho"})
        self.assertContains(r, "El nombre de la mascota es obligatorio")
        self.assertEqual(Mascota.objects.count(), 0)

    def test_cp10_fecha_nacimiento_futura(self):
        futura = (timezone.localdate() + timedelta(days=5)).isoformat()
        r = self.client.post(reverse("mascota_nueva"), {"nombre": "Fito", "especie": "gato", "sexo": "macho", "fecha_nacimiento": futura})
        self.assertContains(r, "no puede ser posterior a hoy")

    def test_cp11_mascota_ajena_403(self):
        otro = crear_usuario("otro@correo.com")
        ajena = crear_mascota(otro)
        r = self.client.get(reverse("mascota_detalle", args=[ajena.pk]))
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, "No tiene permiso para ver esta mascota", status_code=403)

    def test_cp12_vacuna_fechas_invalidas(self):
        m = crear_mascota(self.u)
        r = self.client.post(reverse("vacuna_nueva", args=[m.pk]), {"nombre": "Rabia", "fecha_aplicacion": "2026-06-10", "fecha_proxima": "2026-06-01"})
        self.assertContains(r, "La próxima dosis no puede ser antes de la aplicación")
        self.assertEqual(Vacuna.objects.count(), 0)

    def test_vacuna_valida_aparece_en_carne(self):
        m = crear_mascota(self.u)
        r = self.client.post(reverse("vacuna_nueva", args=[m.pk]), {"nombre": "Rabia", "fecha_aplicacion": "2026-06-10", "fecha_proxima": "2027-06-10"})
        self.assertRedirects(r, reverse("mascota_detalle", args=[m.pk]))
        self.assertContains(self.client.get(reverse("mascota_detalle", args=[m.pk])), "Rabia")

    def test_cp13_cita_en_el_pasado(self):
        m = crear_mascota(self.u)
        pasada = (timezone.localtime() - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M")
        r = self.client.post(reverse("cita_nueva", args=[m.pk]), {"motivo": "Control", "lugar": "", "fecha_hora": pasada})
        self.assertContains(r, "Elija una fecha y hora futuras")
        self.assertEqual(Cita.objects.count(), 0)

    def test_cita_valida(self):
        m = crear_mascota(self.u)
        futura = (timezone.localtime() + timedelta(days=3)).strftime("%Y-%m-%dT%H:%M")
        r = self.client.post(reverse("cita_nueva", args=[m.pk]), {"motivo": "Control", "lugar": "Clínica Sur", "fecha_hora": futura})
        self.assertRedirects(r, reverse("citas"))
        self.assertEqual(Cita.objects.get().estado, "programada")

    def test_cp14_completar_cita_crea_vacuna(self):
        m = crear_mascota(self.u)
        c = Cita.objects.create(mascota=m, motivo="Vacunación", fecha_hora=timezone.now() + timedelta(hours=1))
        r = self.client.post(reverse("cita_completar", args=[c.pk]), {"vacuna_nombre": "Triple", "vacuna_proxima": "", "observaciones": "Sin reacción"})
        self.assertRedirects(r, reverse("citas"))
        c.refresh_from_db()
        self.assertEqual(c.estado, "realizada")
        self.assertEqual(Vacuna.objects.get().nombre, "Triple")

    def test_cp15_completar_cita_revierte_si_falla(self):
        m = crear_mascota(self.u)
        c = Cita.objects.create(mascota=m, motivo="Vacunación", fecha_hora=timezone.now() + timedelta(hours=1))
        with mock.patch("mascotas.views.Vacuna.objects.create", side_effect=RuntimeError("falla")):
            with self.assertRaises(RuntimeError):
                self.client.post(reverse("cita_completar", args=[c.pk]), {"vacuna_nombre": "Triple", "vacuna_proxima": "", "observaciones": ""})
        c.refresh_from_db()
        self.assertEqual(c.estado, "programada")

    def test_cancelar_cita(self):
        m = crear_mascota(self.u)
        c = Cita.objects.create(mascota=m, motivo="Control", fecha_hora=timezone.now() + timedelta(days=2))
        self.client.post(reverse("cita_cancelar", args=[c.pk]))
        c.refresh_from_db()
        self.assertEqual(c.estado, "cancelada")

    def test_cp16_panel_proximas_y_vencidas(self):
        m = crear_mascota(self.u)
        hoy = timezone.localdate()
        Vacuna.objects.create(mascota=m, nombre="Rabia", fecha_aplicacion=hoy - timedelta(days=360), fecha_proxima=hoy + timedelta(days=5))
        Vacuna.objects.create(mascota=m, nombre="Parvovirus", fecha_aplicacion=hoy - timedelta(days=400), fecha_proxima=hoy - timedelta(days=10))
        Vacuna.objects.create(mascota=m, nombre="Lejana", fecha_aplicacion=hoy, fecha_proxima=hoy + timedelta(days=200))
        r = self.client.get(reverse("panel"))
        self.assertContains(r, "Rabia")
        self.assertContains(r, "Parvovirus")
        self.assertContains(r, "Vencida")
        self.assertNotContains(r, "Lejana")

    def test_panel_sin_pendientes(self):
        crear_mascota(self.u)
        self.assertContains(self.client.get(reverse("panel")), "No tiene fechas pendientes en los próximos 30 días")

    def test_vacuna_renovada_no_sale_como_vencida(self):
        m = crear_mascota(self.u)
        hoy = timezone.localdate()
        Vacuna.objects.create(mascota=m, nombre="Rabia", fecha_aplicacion=hoy - timedelta(days=400), fecha_proxima=hoy - timedelta(days=30))
        Vacuna.objects.create(mascota=m, nombre="Rabia", fecha_aplicacion=hoy - timedelta(days=20), fecha_proxima=hoy + timedelta(days=345))
        self.assertNotContains(self.client.get(reverse("panel")), "Vencida")

    def test_cp17_eliminar_mascota_en_cascada(self):
        m = crear_mascota(self.u)
        hoy = timezone.localdate()
        Vacuna.objects.create(mascota=m, nombre="Rabia", fecha_aplicacion=hoy)
        Desparasitacion.objects.create(mascota=m, tipo="interna", producto="Drontal", fecha_aplicacion=hoy)
        Cita.objects.create(mascota=m, motivo="Control", fecha_hora=timezone.now() + timedelta(days=1))
        self.client.post(reverse("mascota_eliminar", args=[m.pk]))
        self.assertEqual(Mascota.objects.count() + Vacuna.objects.count() + Desparasitacion.objects.count() + Cita.objects.count(), 0)


class AdministracionTests(TestCase):
    def setUp(self):
        self.admin = crear_usuario("admin@correo.com", "Admin", staff=True)
        self.normal = crear_usuario("normal@correo.com", "Normal")

    def test_cp18_usuario_normal_no_entra_a_administracion(self):
        self.client.login(username="normal@correo.com", password=CLAVE)
        r = self.client.get(reverse("admin_usuarios"))
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, "No tiene permiso para acceder a esta página", status_code=403)

    def test_cp19_admin_deshabilita_usuario(self):
        self.client.login(username="admin@correo.com", password=CLAVE)
        self.assertContains(self.client.get(reverse("admin_usuarios")), "normal@correo.com")
        self.client.post(reverse("admin_usuario_alternar", args=[self.normal.pk]))
        self.normal.refresh_from_db()
        self.assertFalse(self.normal.is_active)

    def test_admin_no_se_deshabilita_a_si_mismo(self):
        self.client.login(username="admin@correo.com", password=CLAVE)
        self.client.post(reverse("admin_usuario_alternar", args=[self.admin.pk]))
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)
