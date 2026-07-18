import uuid
from django.core.validators import MinValueValidator
from django.db import models
from django.conf import settings


class Material(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=50, unique=True)
    tipo = models.CharField(max_length=50)
    color_contenedor = models.CharField(max_length=30)
    descripcion = models.TextField(blank=True)
    puntos_base = models.PositiveIntegerField(default=10)

    def __str__(self):
        return self.nombre


class EnvironmentalFactor(models.Model):
    """RN-07: factores de conversión configurables, nunca hardcodeados."""
    material = models.OneToOneField(Material, on_delete=models.CASCADE, related_name="factor")
    co2_kg = models.FloatField(validators=[MinValueValidator(0.0001)])
    agua_l = models.FloatField(validators=[MinValueValidator(0.0001)])
    energia_kwh = models.FloatField(validators=[MinValueValidator(0.0001)])


class RecyclingRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reciclajes")
    material = models.ForeignKey(Material, on_delete=models.PROTECT)
    peso = models.DecimalField(max_digits=8, decimal_places=3, validators=[MinValueValidator(0.001)])
    puntos = models.PositiveIntegerField(default=0)
    fecha = models.DateTimeField(auto_now_add=True)
    imagen = models.TextField(blank=True)
    confianza_ia = models.FloatField(default=0.0)
    ubicacion = models.CharField(max_length=120, blank=True)

    class Meta:
        indexes = [models.Index(fields=["usuario", "fecha"])]
        ordering = ["-fecha"]


class EnvironmentalStatistics(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="impacto")
    co2 = models.FloatField(default=0)
    agua = models.FloatField(default=0)
    energia = models.FloatField(default=0)
    peso_total = models.FloatField(default=0)
    ultima_actualizacion = models.DateTimeField(auto_now=True)
