from django.db import models


class Institucion(models.Model):

    nombre = models.CharField(
        max_length=200,
        unique=True
    )

    nit = models.CharField(
        max_length=30,
        blank=True
    )

    direccion = models.CharField(
        max_length=250,
        blank=True
    )

    telefono = models.CharField(
        max_length=30,
        blank=True
    )

    email = models.EmailField(
        blank=True
    )

    activa = models.BooleanField(
        default=True
    )

    creado = models.DateTimeField(
        auto_now_add=True
    )

    actualizado = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["nombre"]
        verbose_name = "Institución"
        verbose_name_plural = "Instituciones"

    def __str__(self):
        return self.nombre