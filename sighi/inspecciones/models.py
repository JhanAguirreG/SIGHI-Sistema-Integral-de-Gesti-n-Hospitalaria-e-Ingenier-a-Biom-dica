from django.db import models
from django.contrib.auth.models import User
import os


class Institucion(models.Model):
    nombre = models.CharField(max_length=200)

    def __str__(self):
        return self.nombre


class Servicio(models.Model):
    nombre = models.CharField(max_length=100)
    institucion = models.ForeignKey(Institucion, on_delete=models.CASCADE)

    def __str__(self):
        return self.nombre


class InspeccionDiaria(models.Model):

    institucion = models.ForeignKey(Institucion, on_delete=models.CASCADE)
    servicio = models.ForeignKey(Servicio, on_delete=models.CASCADE)

    consecutivo = models.IntegerField()
    fecha = models.DateField(auto_now_add=True)

    observaciones = models.TextField(blank=True)

    # Firmas como imágenes reales
    firma_jefe = models.ImageField(upload_to='firmas/', blank=True, null=True)
    firma_verificacion = models.ImageField(upload_to='firmas/', blank=True, null=True)

    pdf = models.FileField(upload_to='pdfs/', blank=True, null=True)

    bloqueado = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.servicio} - {self.consecutivo}"



class Equipo(models.Model):

    ESTADOS = (
        ("OPERATIVO", "OPERATIVO"),
        ("MANTENIMIENTO", "MANTENIMIENTO"),
        ("FUERA_SERVICIO", "FUERA DE SERVICIO"),
        ("BAJA", "BAJA"),
    )

    RIESGOS = (
        ("I", "RIESGO I"),
        ("IIA", "RIESGO IIA"),
        ("IIB", "RIESGO IIB"),
        ("III", "RIESGO III"),
    )

    servicio = models.ForeignKey(
        Servicio,
        on_delete=models.CASCADE,
        related_name="equipos"
    )

    nombre = models.CharField(max_length=200)

    marca = models.CharField(max_length=120, blank=True)

    modelo = models.CharField(max_length=120, blank=True)

    serie = models.CharField(max_length=120, unique=True)

    activo_fijo = models.CharField(max_length=120, blank=True)

    registro_invima = models.CharField(max_length=120, blank=True)

    fabricante = models.CharField(max_length=120, blank=True)

    pais_fabricacion = models.CharField(max_length=120, blank=True)

    riesgo = models.CharField(
        max_length=10,
        choices=RIESGOS,
        default="I"
    )

    estado = models.CharField(
        max_length=30,
        choices=ESTADOS,
        default="OPERATIVO"
    )

    ubicacion = models.CharField(max_length=150, blank=True)

    fecha_compra = models.DateField(null=True, blank=True)

    fecha_instalacion = models.DateField(null=True, blank=True)

    vida_util = models.IntegerField(default=10)

    requiere_mantenimiento = models.BooleanField(default=True)

    requiere_calibracion = models.BooleanField(default=False)

    periodicidad_mantenimiento = models.IntegerField(default=6)

    periodicidad_calibracion = models.IntegerField(default=12)

    observaciones = models.TextField(blank=True)

    fotografia = models.ImageField(
        upload_to="equipos/",
        blank=True,
        null=True
    )

    manual = models.FileField(
        upload_to="manuales/",
        blank=True,
        null=True
    )

    codigo_qr = models.ImageField(
        upload_to="qr/",
        blank=True,
        null=True
    )

    creado = models.DateTimeField(auto_now_add=True)

    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} - {self.serie}"