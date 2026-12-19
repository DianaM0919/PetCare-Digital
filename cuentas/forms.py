from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

User = get_user_model()


def aplicar_bootstrap(formulario):
    """Le pone a cada campo las clases de Bootstrap para que se vea bien."""
    for campo in formulario.fields.values():
        if isinstance(campo.widget, forms.Select):
            campo.widget.attrs["class"] = "form-select form-select-lg"
        else:
            campo.widget.attrs["class"] = "form-control form-control-lg"


class RegistroForm(forms.Form):
    nombre = forms.CharField(
        label="Nombre completo",
        max_length=80,
        error_messages={"required": "Complete todos los campos"},
    )
    correo = forms.EmailField(
        label="Correo",
        max_length=150,
        error_messages={"required": "Complete todos los campos", "invalid": "Escriba un correo válido"},
    )
    password1 = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput,
        error_messages={"required": "Complete todos los campos"},
    )
    password2 = forms.CharField(
        label="Repita la contraseña",
        widget=forms.PasswordInput,
        error_messages={"required": "Complete todos los campos"},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        aplicar_bootstrap(self)

    def clean_correo(self):
        correo = self.cleaned_data["correo"].strip().lower()
        if User.objects.filter(username__iexact=correo).exists():
            raise ValidationError("Correo ya registrado")
        return correo

    def clean_password1(self):
        clave = self.cleaned_data["password1"]
        if len(clave) < 8:
            raise ValidationError("La contraseña debe tener mínimo 8 caracteres")
        return clave

    def clean(self):
        datos = super().clean()
        clave1, clave2 = datos.get("password1"), datos.get("password2")
        if clave1 and clave2 and clave1 != clave2:
            self.add_error("password2", "Las contraseñas no coinciden")
        elif clave1 and clave2:
            try:
                validate_password(clave1)
            except ValidationError as error:
                self.add_error("password1", error)
        return datos

    def save(self):
        correo = self.cleaned_data["correo"]
        # Django guarda la contraseña cifrada (PBKDF2), nunca en texto claro.
        return User.objects.create_user(
            username=correo,
            email=correo,
            password=self.cleaned_data["password1"],
            first_name=self.cleaned_data["nombre"],
        )


class LoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Correo o contraseña incorrectos",
        "inactive": "Su cuenta está deshabilitada. Comuníquese con el administrador",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Correo"
        self.fields["username"].error_messages["required"] = "Escriba su correo"
        self.fields["password"].error_messages["required"] = "Escriba su contraseña"
        aplicar_bootstrap(self)

    def clean_username(self):
        return self.cleaned_data["username"].strip().lower()
