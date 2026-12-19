from django.utils.cache import add_never_cache_headers


class SinCacheMiddleware:
    """Evita que el navegador guarde páginas privadas.

    Así, después de cerrar sesión, el botón Atrás no muestra datos de la cuenta (HU3).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.user.is_authenticated:
            add_never_cache_headers(response)
        return response
