from django import forms
from django.utils import timezone

from cuentas.forms import aplicar_bootstrap

from .models import Cita, Desparasitacion, Mascota, Vacuna

FECHA = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


class MascotaForm(forms.ModelForm):
    class Meta:
        model = Mascota
        fields = ["nombre", "especie", "raza", "sexo", "fecha_nacimiento"]
        widgets = {"fecha_nacimiento": FECHA}
        error_messages = {
            "nombre": {"required": "El nombre de la mascota es obligatorio"},
            "especie": {"required": "Seleccione la especie"},
            "sexo": {"required": "Seleccione el sexo"},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        aplicar_bootstrap(self)

    def clean_fecha_nacimiento(self):
        fecha = self.cleaned_data["fecha_nacimiento"]
        if fecha and fecha > timezone.localdate():
            raise forms.ValidationError("La fecha de nacimiento no puede ser posterior a hoy")
        return fecha


class VacunaForm(forms.ModelForm):
    class Meta:
        model = Vacuna
        fields = ["nombre", "fecha_aplicacion", "fecha_proxima", "observaciones"]
        widgets = {
            "fecha_aplicacion": FECHA,
            "fecha_proxima": FECHA,
            "observaciones": forms.Textarea(attrs={"rows": 3}),
        }
        labels = {"fecha_proxima": "Fecha de la próxima dosis"}
        error_messages = {
            "nombre": {"required": "Escriba el nombre de la vacuna"},
            "fecha_aplicacion": {"required": "Indique la fecha de aplicación"},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        aplicar_bootstrap(self)


class DesparasitacionForm(forms.ModelForm):
    class Meta:
        model = Desparasitacion
        fields = ["tipo", "producto", "fecha_aplicacion", "fecha_proxima"]
        widgets = {"fecha_aplicacion": FECHA, "fecha_proxima": FECHA}
        labels = {"fecha_proxima": "Fecha de la siguiente aplicación"}
        error_messages = {
            "tipo": {"required": "Seleccione el tipo de desparasitación"},
            "producto": {"required": "Escriba el producto aplicado"},
            "fecha_aplicacion": {"required": "Indique la fecha de aplicación"},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        aplicar_bootstrap(self)


class CitaForm(forms.ModelForm):
    fecha_hora = forms.DateTimeField(
        label="Fecha y hora",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        input_formats=["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"],
        error_messages={"required": "Elija una fecha y hora", "invalid": "Elija una fecha y hora válidas"},
    )

    class Meta:
        model = Cita
        fields = ["motivo", "lugar", "fecha_hora"]
        error_messages = {"motivo": {"required": "Escriba el motivo de la cita"}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        aplicar_bootstrap(self)

    def clean_fecha_hora(self):
        fecha = self.cleaned_data["fecha_hora"]
        # Solo se exige fecha futura al crear la cita o cuando se cambia la fecha.
        if (self.instance.pk is None or "fecha_hora" in self.changed_data) and fecha < timezone.now():
            raise forms.ValidationError("Elija una fecha y hora futuras")
        return fecha


class CompletarCitaForm(forms.Form):
    """Al marcar una cita como realizada se puede registrar, en el mismo paso, la vacuna aplicada."""

    vacuna_nombre = forms.CharField(label="Vacuna aplicada en la cita (opcional)", max_length=80, required=False)
    vacuna_proxima = forms.DateField(label="Fecha de la próxima dosis", required=False, widget=FECHA)
    observaciones = forms.CharField(
        label="Observaciones", required=False, widget=forms.Textarea(attrs={"rows": 3})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        aplicar_bootstrap(self)

    def clean(self):
        datos = super().clean()
        if datos.get("vacuna_proxima") and not datos.get("vacuna_nombre"):
            self.add_error("vacuna_nombre", "Escriba el nombre de la vacuna aplicada")
        if datos.get("vacuna_proxima") and datos["vacuna_proxima"] < timezone.localdate():
            self.add_error("vacuna_proxima", "La próxima dosis debe ser una fecha futura")
        return datos
