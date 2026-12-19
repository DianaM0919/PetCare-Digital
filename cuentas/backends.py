from django.contrib.auth.backends import ModelBackend


class CorreoBackend(ModelBackend):
    """Igual que el backend normal de Django, con un ajuste.

    Deja que una cuenta deshabilitada pase por authenticate() para que el formulario
    pueda decir "Su cuenta está deshabilitada". Pero get_user() devuelve None si la cuenta
    está inactiva, así que cualquier sesión abierta de esa persona deja de funcionar.
    """

    def user_can_authenticate(self, user):
        return True

    def get_user(self, user_id):
        usuario = super().get_user(user_id)
        if usuario is not None and not usuario.is_active:
            return None
        return usuario
