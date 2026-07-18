"""Lógica de negocio central: registrar reciclaje dispara XP, mascota,
impacto ambiental, retos, campañas y logros (flujo 13.23 del SAD)."""
from datetime import date, timedelta
from decimal import Decimal
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from apps.gamification.models import (
    Achievement, Campaign, Challenge, Level, Pet, UserAchievement,
    UserChallenge, UserStats, get_config,
)
from .models import EnvironmentalStatistics, Material, RecyclingRecord


class DuplicateRecyclingError(Exception):
    """RN-03: no puede registrarse dos veces el mismo reciclaje."""


COOLDOWN_SECONDS = 45  # fallback; el valor real vive en Configuration


def _nivel_para(xp: int) -> int:
    nivel = 1
    for lv in Level.objects.all():
        if xp >= lv.xp_requerido:
            nivel = lv.numero
    return nivel


def _otorgar_logros(usuario, stats, impacto):
    """Evalúa y otorga logros automáticamente. Devuelve los recién desbloqueados."""
    total = usuario.reciclajes.count()
    botellas = usuario.reciclajes.filter(material__nombre="PET").count()
    carton = usuario.reciclajes.filter(material__nombre="Cartón").count()

    condiciones = {
        "Primer reciclaje": total >= 1,
        "100 botellas": botellas >= 100,
        "Maestro del cartón": carton >= 50,
        "Guerrero Verde": stats.racha_dias >= 7,
        "EcoHéroe": impacto.peso_total >= 50,
    }
    obtenidos = set(usuario.logros.values_list("logro__nombre", flat=True))
    nuevos = []
    for nombre, cumple in condiciones.items():
        if cumple and nombre not in obtenidos:
            logro = Achievement.objects.filter(nombre=nombre).first()
            if logro:
                UserAchievement.objects.create(usuario=usuario, logro=logro)
                stats.xp += logro.xp_recompensa
                nuevos.append({"nombre": logro.nombre, "icono": logro.icono, "xp": logro.xp_recompensa})
    return nuevos


@transaction.atomic
def registrar_reciclaje(usuario, material: Material, peso: Decimal, confianza: float = 0.0, imagen: str = "", ubicacion: str = ""):
    # Bloqueo por usuario: serializa reciclajes concurrentes del mismo usuario
    # para que el chequeo de cooldown (RN-03) y el INSERT sean atómicos entre
    # requests simultáneos (evita el TOCTOU de dos reciclajes duplicados a la vez).
    stats, _ = UserStats.objects.select_for_update().get_or_create(usuario=usuario)

    # RN-03: antiduplicado por cooldown usuario+material
    cooldown = get_config("RECYCLE_COOLDOWN", COOLDOWN_SECONDS)
    limite = timezone.now() - timedelta(seconds=cooldown)
    if RecyclingRecord.objects.filter(usuario=usuario, material=material, fecha__gte=limite).exists():
        raise DuplicateRecyclingError(
            f"Ya registraste {material.nombre} hace menos de {cooldown} segundos."
        )

    puntos = material.puntos_base
    record = RecyclingRecord.objects.create(
        usuario=usuario, material=material, peso=peso, puntos=puntos,
        confianza_ia=confianza, imagen=imagen, ubicacion=ubicacion,
    )

    # 1. XP, nivel y racha
    stats.xp += puntos
    hoy = date.today()
    if stats.ultimo_reciclaje == hoy - timedelta(days=1):
        stats.racha_dias += 1
    elif stats.ultimo_reciclaje != hoy:
        stats.racha_dias = 1
    stats.ultimo_reciclaje = hoy

    # 2. Mascota (RN-09: energía acotada 0-100)
    pet, _ = Pet.objects.select_for_update().get_or_create(usuario=usuario)
    pet.experiencia += puntos
    pet.energia = min(100, pet.energia + 10)
    pet.felicidad = min(100, pet.felicidad + 10)
    pet.estado = Pet.Estado.FELIZ

    # 3. Impacto ambiental (RN-07: siempre automático, desde factores en BD)
    impacto, _ = EnvironmentalStatistics.objects.select_for_update().get_or_create(usuario=usuario)
    factor = getattr(material, "factor", None)
    peso_f = float(peso)
    if factor:
        impacto.co2 += factor.co2_kg * peso_f
        impacto.agua += factor.agua_l * peso_f
        impacto.energia += factor.energia_kwh * peso_f
    impacto.peso_total += peso_f
    impacto.save()

    # 4. Retos activos
    activos = Challenge.objects.filter(fecha_inicio__lte=hoy, fecha_fin__gte=hoy)
    retos_completados = []
    for reto in activos:
        if reto.material and reto.material_id != material.id:
            continue
        uc, _ = UserChallenge.objects.get_or_create(usuario=usuario, reto=reto)
        if uc.completado:
            continue
        uc.avance += 1 if reto.tipo == "CANTIDAD" else int(peso_f * 1000)
        if uc.avance >= reto.objetivo:
            uc.completado = True
            stats.xp += reto.recompensa_xp
            retos_completados.append({"nombre": reto.nombre, "xp": reto.recompensa_xp})
        uc.save()

    # 5. Campañas activas: el avance institucional crece con cada reciclaje
    Campaign.objects.filter(fecha_inicio__lte=hoy, fecha_fin__gte=hoy).update(avance=F("avance") + 1)

    # 6. Logros automáticos
    logros_nuevos = _otorgar_logros(usuario, stats, impacto)

    # Nivel final (incluye XP de retos y logros) y mascota evoluciona
    stats.nivel = _nivel_para(stats.xp)
    stats.save()
    nuevo_nivel_pet = stats.nivel // 5 + 1
    if nuevo_nivel_pet > pet.nivel:
        pet.nivel = nuevo_nivel_pet
        pet.estado = Pet.Estado.EVOLUCIONADA
    pet.save()

    return record, stats, pet, impacto, logros_nuevos, retos_completados
