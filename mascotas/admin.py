from django.contrib import admin

from .models import Cita, Desparasitacion, Mascota, Vacuna

admin.site.register(Mascota)
admin.site.register(Vacuna)
admin.site.register(Desparasitacion)
admin.site.register(Cita)
