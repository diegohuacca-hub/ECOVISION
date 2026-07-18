from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from apps.users.models import Career, Classroom
from apps.recycling.models import Material, EnvironmentalFactor
from apps.gamification.models import Level, Achievement, Challenge, PetItem, Configuration


class Command(BaseCommand):
    help = "Datos iniciales de EcoVision (materiales, factores, niveles, retos, admin)"

    def handle(self, *args, **kwargs):
        # Carreras
        for nombre, color in [("Software", "#1976D2"), ("Electrónica", "#F57C00"),
                              ("Redes", "#7B1FA2"), ("Mecatrónica", "#388E3C")]:
            c, _ = Career.objects.get_or_create(nombre=nombre, defaults={"color": color})
            Classroom.objects.get_or_create(nombre="A", carrera=c, defaults={"semestre": 4})

        # Materiales y factores ambientales (11.8)
        materiales = [
            ("PET", "Plástico", "amarillo", 10, 2.3, 60, 5.5),
            ("Papel", "Papel", "azul", 8, 1.5, 35, 4.0),
            ("Cartón", "Papel", "azul", 8, 1.1, 30, 3.5),
            ("Vidrio", "Vidrio", "verde", 12, 0.8, 5, 1.2),
            ("Lata", "Metal", "rojo", 15, 9.2, 10, 14.0),
            ("Electrónicos", "RAEE", "gris", 25, 15.0, 80, 20.0),
        ]
        for nombre, tipo, color, pts, co2, agua, energia in materiales:
            m, _ = Material.objects.get_or_create(
                nombre=nombre, defaults={"tipo": tipo, "color_contenedor": color, "puntos_base": pts})
            EnvironmentalFactor.objects.get_or_create(
                material=m, defaults={"co2_kg": co2, "agua_l": agua, "energia_kwh": energia})

        # Niveles
        for n in range(1, 21):
            Level.objects.get_or_create(numero=n, defaults={"xp_requerido": int(75 * (n - 1) ** 1.5)})

        # Logros e ítems
        for nombre, icono in [("Primer reciclaje", "🌱"), ("100 botellas", "🍾"),
                              ("Maestro del cartón", "📦"), ("Guerrero Verde", "🛡️"), ("EcoHéroe", "🦸")]:
            Achievement.objects.get_or_create(nombre=nombre, defaults={"descripcion": nombre, "icono": icono})
        for nombre, icono, nivel in [("Sombrero", "🎩", 2), ("Mochila", "🎒", 4), ("Anteojos", "🕶️", 6), ("Alas", "🪽", 8), ("Medalla", "🏅", 10)]:
            PetItem.objects.get_or_create(nombre=nombre, defaults={"icono": icono, "nivel_requerido": nivel})

        # Reto activo
        pet = Material.objects.get(nombre="PET")
        Challenge.objects.get_or_create(
            nombre="Semana PET",
            defaults={"descripcion": "Recicla 5 botellas PET esta semana", "objetivo": 5,
                      "material": pet, "fecha_inicio": date.today(),
                      "fecha_fin": date.today() + timedelta(days=7), "recompensa_xp": 100})

        # Configuración administrable (12.24)
        for clave, valor, desc in [
            ("FACE_THRESHOLD", "0.55", "Umbral facial RN-05 (confianza=1-distancia; misma persona suele dar 0.55-0.70)"),
            ("RECYCLE_COOLDOWN", "45", "Segundos de antiduplicado por usuario+material (RN-03)"),
        ]:
            Configuration.objects.get_or_create(clave=clave, defaults={"valor": valor, "descripcion": desc})

        # Admin
        User = get_user_model()
        if not User.objects.filter(email="admin@ecovision.pe").exists():
            User.objects.create_superuser(username="admin", email="admin@ecovision.pe",
                                          password="EcoVision2026#", rol="ADMIN")
        self.stdout.write(self.style.SUCCESS("Seed completado ✔"))
