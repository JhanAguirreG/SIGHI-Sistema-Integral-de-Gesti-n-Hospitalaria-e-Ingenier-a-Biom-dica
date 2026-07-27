from django.contrib import admin

from inspecciones.models import Institucion

@admin.register(Institucion)
class InstitucionAdmin(admin.ModelAdmin):

    list_display = (
        "nombre",
        "nit",
        "telefono",
        "activa",
    )

    search_fields = (
        "nombre",
        "nit",
    )

    list_filter = (
        "activa",
    )