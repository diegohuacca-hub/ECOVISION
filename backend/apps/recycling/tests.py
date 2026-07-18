"""Tests del núcleo de negocio: registrar_reciclaje (13.23) y reglas RN."""
from datetime import date, timedelta
from decimal import Decimal
from django.test import TestCase
from django.core.management import call_command
from django.contrib.auth import get_user_model

from apps.gamification.models import Pet, UserStats, Configuration
from apps.gamification.services import actualizar_estado_mascota
from apps.recycling.models import Material, EnvironmentalStatistics
from apps.recycling.services import registrar_reciclaje, DuplicateRecyclingError

User = get_user_model()


class RecyclingServiceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_data")
        cls.pet_material = Material.objects.get(nombre="PET")

    def setUp(self):
        self.user = User.objects.create_user(
            username="diego@t.pe", email="diego@t.pe", password="123456", first_name="Diego")
        Pet.objects.create(usuario=self.user)
        UserStats.objects.create(usuario=self.user)
        EnvironmentalStatistics.objects.create(usuario=self.user)

    def test_reciclaje_suma_xp_y_racha(self):
        _, stats, _, _, _, _ = registrar_reciclaje(self.user, self.pet_material, Decimal("0.5"))
        self.assertGreaterEqual(stats.xp, self.pet_material.puntos_base)
        self.assertEqual(stats.racha_dias, 1)

    def test_impacto_ambiental_automatico_rn07(self):
        _, _, _, impacto, _, _ = registrar_reciclaje(self.user, self.pet_material, Decimal("1.0"))
        factor = self.pet_material.factor
        self.assertAlmostEqual(impacto.co2, factor.co2_kg, places=2)
        self.assertAlmostEqual(impacto.agua, factor.agua_l, places=1)

    def test_primer_reciclaje_otorga_logro(self):
        _, _, _, _, logros, _ = registrar_reciclaje(self.user, self.pet_material, Decimal("0.3"))
        self.assertIn("Primer reciclaje", [l["nombre"] for l in logros])

    def test_antiduplicado_rn03(self):
        registrar_reciclaje(self.user, self.pet_material, Decimal("0.5"))
        with self.assertRaises(DuplicateRecyclingError):
            registrar_reciclaje(self.user, self.pet_material, Decimal("0.5"))

    def test_cooldown_configurable_1224(self):
        Configuration.objects.filter(clave="RECYCLE_COOLDOWN").update(valor="0")
        registrar_reciclaje(self.user, self.pet_material, Decimal("0.5"))
        # con cooldown 0 el segundo registro pasa
        registrar_reciclaje(self.user, self.pet_material, Decimal("0.5"))
        self.assertEqual(self.user.reciclajes.count(), 2)

    def test_reto_avanza_y_completa(self):
        Configuration.objects.filter(clave="RECYCLE_COOLDOWN").update(valor="0")
        for _ in range(5):
            _, _, _, _, _, retos = registrar_reciclaje(self.user, self.pet_material, Decimal("0.2"))
        self.assertIn("Semana PET", [r["nombre"] for r in retos])

    def test_energia_mascota_nunca_negativa_rn09(self):
        stats = self.user.stats
        stats.ultimo_reciclaje = date.today() - timedelta(days=30)
        stats.save()
        pet = actualizar_estado_mascota(self.user)
        self.assertGreaterEqual(pet.energia, 0)
        self.assertEqual(pet.estado, Pet.Estado.ENFERMA)


class PermissionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_data")

    def _login(self, email, password):
        r = self.client.post("/api/v1/auth/login", {"email": email, "password": password},
                             content_type="application/json")
        return {"HTTP_AUTHORIZATION": f"Bearer {r.json()['access']}"}

    def test_estudiante_no_accede_admin(self):
        self.client.post("/api/v1/auth/register", {
            "first_name": "Leo", "last_name": "P", "email": "leo@t.pe", "password": "123456"},
            content_type="application/json")
        h = self._login("leo@t.pe", "123456")
        self.assertEqual(self.client.get("/api/v1/admin/dashboard", **h).status_code, 403)
        self.assertEqual(self.client.get("/api/v1/admin/users", **h).status_code, 403)

    def test_admin_accede_dashboard(self):
        h = self._login("admin@ecovision.pe", "EcoVision2026#")
        self.assertEqual(self.client.get("/api/v1/admin/dashboard", **h).status_code, 200)

    def test_sin_token_401(self):
        self.assertEqual(self.client.get("/api/v1/dashboard").status_code, 401)
