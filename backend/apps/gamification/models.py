import uuid
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.conf import settings


class Level(models.Model):
    numero = models.PositiveIntegerField(unique=True)
    xp_requerido = models.PositiveIntegerField()

    class Meta:
        ordering = ["numero"]


class Pet(models.Model):
    """RN-01: una única mascota por usuario. RN-09: energía nunca negativa."""
    class Estado(models.TextChoices):
        DORMIDA = "DORMIDA"
        FELIZ = "FELIZ"
        HAMBRIENTA = "HAMBRIENTA"
        TRISTE = "TRISTE"
        ENFERMA = "ENFERMA"
        EVOLUCIONADA = "EVOLUCIONADA"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mascota")
    nombre = models.CharField(max_length=50, default="Eco")
    nivel = models.PositiveIntegerField(default=1)
    energia = models.PositiveIntegerField(default=100, validators=[MaxValueValidator(100)])
    felicidad = models.PositiveIntegerField(default=100, validators=[MaxValueValidator(100)])
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.FELIZ)
    experiencia = models.PositiveIntegerField(default=0)
    ultima_actualizacion = models.DateTimeField(auto_now=True)


class PetItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=50, unique=True)
    nivel_requerido = models.PositiveIntegerField(default=1)
    icono = models.CharField(max_length=10, default="🎩")


class Inventory(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="inventario")
    accesorio = models.ForeignKey(PetItem, on_delete=models.CASCADE)
    fecha = models.DateTimeField(auto_now_add=True)
    equipado = models.BooleanField(default=False)

    class Meta:
        unique_together = ("usuario", "accesorio")


class Achievement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField()
    icono = models.CharField(max_length=10, default="🏅")
    xp_recompensa = models.PositiveIntegerField(default=50)


class UserAchievement(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="logros")
    logro = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "logro")


class Challenge(models.Model):
    """RN-06: los retos poseen fecha de inicio y fin."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    objetivo = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    tipo = models.CharField(max_length=30, default="CANTIDAD")  # CANTIDAD | PESO
    material = models.ForeignKey("recycling.Material", null=True, blank=True, on_delete=models.SET_NULL)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    recompensa_xp = models.PositiveIntegerField(default=100)


class UserChallenge(models.Model):
    """RN: un usuario no puede completar el mismo reto más de una vez."""
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="retos")
    reto = models.ForeignKey(Challenge, on_delete=models.CASCADE)
    avance = models.PositiveIntegerField(default=0)
    completado = models.BooleanField(default=False)

    class Meta:
        unique_together = ("usuario", "reto")


class Campaign(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    meta = models.PositiveIntegerField()
    premio = models.CharField(max_length=200, blank=True)
    avance = models.PositiveIntegerField(default=0)


class UserStats(models.Model):
    """XP, nivel y racha del usuario (fuente del ranking, RN-08)."""
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="stats")
    xp = models.PositiveIntegerField(default=0)
    nivel = models.PositiveIntegerField(default=1)
    racha_dias = models.PositiveIntegerField(default=0)
    ultimo_reciclaje = models.DateField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["-xp"])]


class Configuration(models.Model):
    """12.24: parámetros administrables sin modificar código."""
    clave = models.CharField(max_length=50, unique=True)
    valor = models.CharField(max_length=200)
    descripcion = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.clave}={self.valor}"


def get_config(clave: str, default):
    """Lee un parámetro de configuración con fallback seguro."""
    try:
        return type(default)(Configuration.objects.get(clave=clave).valor)
    except (Configuration.DoesNotExist, ValueError, TypeError):
        return default
