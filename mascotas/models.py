from django.conf import settings
from django.db import models
from django.db.models import F, Q


class Mascota(models.Model):
    ESPECIES = [("perro", "Perro"), ("gato", "Gato")]
    SEXOS = [("macho", "Macho"), ("hembra", "Hembra")]

    id_mascota = models.AutoField(primary_key=True)
    # Cada mascota pertenece a un usuario. Si se borra el usuario, se borran sus mascotas.
    propietario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mascotas", db_column="id_usuario"
    )
    nombre = models.CharField(max_length=60)
    especie = models.CharField(max_length=10, choices=ESPECIES)
    raza = models.CharField(max_length=60, blank=True)
    sexo = models.CharField(max_length=10, choices=SEXOS)
    fecha_nacimiento = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "mascotas"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Vacuna(models.Model):
    id_vacuna = models.AutoField(primary_key=True)
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE, related_name="vacunas", db_column="id_mascota")
    nombre = models.CharField(max_length=80)
    fecha_aplicacion = models.DateField()
    fecha_proxima = models.DateField(null=True, blank=True)
    observaciones = models.TextField(blank=True)

    class Meta:
        db_table = "vacunas"
        ordering = ["-fecha_aplicacion"]
        constraints = [
            # La base de datos también impide una próxima dosis anterior a la aplicación.
            models.CheckConstraint(
                condition=Q(fecha_proxima__isnull=True) | Q(fecha_proxima__gte=F("fecha_aplicacion")),
                name="ck_vacunas_fechas",
                violation_error_message="La próxima dosis no puede ser antes de la aplicación",
            )
        ]

    def __str__(self):
        return f"{self.nombre} ({self.mascota})"


class Desparasitacion(models.Model):
    TIPOS = [("interna", "Interna"), ("externa", "Externa")]

    id_desparasitacion = models.AutoField(primary_key=True)
    mascota = models.ForeignKey(
        Mascota, on_delete=models.CASCADE, related_name="desparasitaciones", db_column="id_mascota"
    )
    tipo = models.CharField(max_length=10, choices=TIPOS)
    producto = models.CharField(max_length=80)
    fecha_aplicacion = models.DateField()
    fecha_proxima = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "desparasitaciones"
        ordering = ["-fecha_aplicacion"]
        verbose_name_plural = "desparasitaciones"
        constraints = [
            models.CheckConstraint(
                condition=Q(fecha_proxima__isnull=True) | Q(fecha_proxima__gte=F("fecha_aplicacion")),
                name="ck_despar_fechas",
                violation_error_message="La siguiente aplicación no puede ser antes de la fecha de aplicación",
            )
        ]

    def __str__(self):
        return f"{self.producto} ({self.mascota})"


class Cita(models.Model):
    ESTADOS = [("programada", "Programada"), ("realizada", "Realizada"), ("cancelada", "Cancelada")]

    id_cita = models.AutoField(primary_key=True)
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE, related_name="citas", db_column="id_mascota")
    motivo = models.CharField(max_length=120)
    lugar = models.CharField(max_length=120, blank=True)
    fecha_hora = models.DateTimeField()
    estado = models.CharField(max_length=12, choices=ESTADOS, default="programada")

    class Meta:
        db_table = "citas"
        ordering = ["fecha_hora"]

    def __str__(self):
        return f"{self.motivo} ({self.mascota})"
