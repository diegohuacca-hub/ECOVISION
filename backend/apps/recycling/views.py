import base64, logging, uuid
import requests
from pathlib import Path
from decimal import Decimal, InvalidOperation
from django.conf import settings
from rest_framework.decorators import api_view

logger = logging.getLogger("ecovision")
from rest_framework.response import Response

from apps.users.views import ok, fail
from .models import Material, RecyclingRecord
from .services import registrar_reciclaje, DuplicateRecyclingError


@api_view(["POST"])
def detect(request):
    """Proxy al servicio de IA (YOLOv11)."""
    image = request.data.get("image")
    if not image:
        return fail("Se requiere el campo image (base64)")
    try:
        r = requests.post(f"{settings.AI_SERVICE_URL}/vision/detect", json={"image": image}, timeout=60)
        payload = r.json()
    except requests.RequestException:
        return fail("El servicio de visión no está disponible", code=503)
    if not payload.get("success"):
        return fail(payload.get("message", "No se pudo identificar el residuo"), code=422)
    material = Material.objects.filter(nombre__iexact=payload["material"]).first()
    return ok({
        "material": payload["material"],
        "confidence": payload["confidence"],
        "contenedor": material.color_contenedor if material else None,
        "instruccion": f"Deposita en el contenedor {material.color_contenedor}" if material else "Material no configurado",
    })


@api_view(["POST"])
def create_recycling(request):
    nombre = request.data.get("material")
    material = Material.objects.filter(nombre__iexact=nombre or "").first()
    if not material:
        return fail("Material inválido (RN-04)", code=422)
    try:
        peso = Decimal(str(request.data.get("weight", "0")))
        assert peso > 0
    except (InvalidOperation, AssertionError):
        return fail("Peso inválido", code=422)

    # Evidencia auditable: la imagen capturada se guarda en disco
    imagen_path = ""
    raw = request.data.get("image", "")
    if raw:
        try:
            data = base64.b64decode(raw.split(",")[-1])
            folder = Path(settings.MEDIA_ROOT) / "evidencias"
            folder.mkdir(parents=True, exist_ok=True)
            fname = f"{uuid.uuid4()}.jpg"
            (folder / fname).write_bytes(data)
            imagen_path = f"evidencias/{fname}"
        except Exception:
            logger.warning("No se pudo guardar la evidencia de %s", request.user.email)

    try:
        record, stats, pet, impacto, logros, retos = registrar_reciclaje(
            request.user, material, peso,
            confianza=float(request.data.get("confidence", 0)),
            imagen=imagen_path,
            ubicacion=request.data.get("location", ""),
        )
        logger.info("RECICLAJE user=%s material=%s peso=%s", request.user.email, material.nombre, peso)
    except DuplicateRecyclingError as e:
        return fail(str(e), code=409)
    return ok({
        "achievements": logros,
        "challenges_completed": retos,
        "record": str(record.id),
        "xp": stats.xp,
        "level": stats.nivel,
        "streak": stats.racha_dias,
        "pet": {"level": pet.nivel, "energy": pet.energia, "state": pet.estado},
        "impact": {"co2": round(impacto.co2, 2), "water": round(impacto.agua, 1), "energy": round(impacto.energia, 2)},
    }, "Reciclaje registrado", 201)


@api_view(["GET"])
def history(request):
    qs = request.user.reciclajes.select_related("material")[:50]
    return ok([{
        "id": str(r.id), "material": r.material.nombre, "peso": float(r.peso),
        "puntos": r.puntos, "fecha": r.fecha.isoformat(),
    } for r in qs])


@api_view(["GET"])
def environment(request):
    i = request.user.impacto
    return ok({"co2": round(i.co2, 2), "water": round(i.agua, 1), "energy": round(i.energia, 2), "weight": round(i.peso_total, 2)})


@api_view(["GET"])
def dashboard(request):
    from apps.gamification.services import actualizar_estado_mascota
    stats = request.user.stats
    pet = actualizar_estado_mascota(request.user)
    i = request.user.impacto
    por_material = {}
    for r in request.user.reciclajes.select_related("material"):
        por_material[r.material.nombre] = por_material.get(r.material.nombre, 0) + 1
    return ok({
        "level": stats.nivel, "xp": stats.xp, "streak": stats.racha_dias,
        "pet": {"name": pet.nombre, "level": pet.nivel, "energy": pet.energia, "state": pet.estado},
        "impact": {"co2": round(i.co2, 2), "water": round(i.agua, 1), "energy": round(i.energia, 2)},
        "materials": por_material,
    })
