from django.contrib import admin

from inspecciones.models import Servicio


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):

    list_display = (
        "nombre",
        "institucion",
    )

    search_fields = (
        "nombre",
    )

    list_filter = (
        "institucion",
    )