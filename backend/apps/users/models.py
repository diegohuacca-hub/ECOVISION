import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class Career(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100, unique=True)
    color = models.CharField(max_length=7, default="#2E7D32")
    logo = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Classroom(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=50)
    carrera = models.ForeignKey(Career, on_delete=models.CASCADE, related_name="salones")
    semestre = models.PositiveSmallIntegerField(default=1)

    class Meta:
        unique_together = ("nombre", "carrera")

    def __str__(self):
        return f"{self.nombre} - {self.carrera.nombre}"


class User(AbstractUser):
    class Rol(models.TextChoices):
        ESTUDIANTE = "ESTUDIANTE"
        DOCENTE = "DOCENTE"
        ADMIN = "ADMIN"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    foto = models.TextField(blank=True)
    carrera = models.ForeignKey(Career, null=True, blank=True, on_delete=models.SET_NULL)
    salon = models.ForeignKey(Classroom, null=True, blank=True, on_delete=models.SET_NULL)
    rol = models.CharField(max_length=15, choices=Rol.choices, default=Rol.ESTUDIANTE)
    tutorial_visto = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        indexes = [models.Index(fields=["email"])]


class FaceEmbedding(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name="rostro")
    embedding = models.JSONField()  # vector de 128 floats (face_recognition)
    confianza = models.FloatField(default=1.0)
    fecha = models.DateTimeField(auto_now_add=True)
