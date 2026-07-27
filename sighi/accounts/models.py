from django.db import models
from django.contrib.auth.models import User


class PerfilUsuario(models.Model):

    ROLES = [

        ("SUPERADMIN", "Super Administrador"),

        ("ADMIN_CLINICA", "Administrador"),

        ("BIOMEDICO", "Biomédico")

    ]

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="perfil"
    )

    institucion = models.ForeignKey(
        "inspecciones.Institucion",
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    rol = models.CharField(
        max_length=30,
        choices=ROLES,
        default="BIOMEDICO"
    )

    def __str__(self):
        return self.usuario.username