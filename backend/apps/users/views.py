import logging
import requests
from django.conf import settings

logger = logging.getLogger("ecovision")
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from apps.gamification.models import Pet, UserStats
from apps.recycling.models import EnvironmentalStatistics
from .models import Career, FaceEmbedding, User
from .serializers import RegisterSerializer, ProfileSerializer


def ok(data=None, message="Operación realizada correctamente", code=200):
    return Response({"success": True, "message": message, "data": {} if data is None else data}, status=code)


def fail(message, errors=None, code=400):
    return Response({"success": False, "message": message, "errors": errors or {}}, status=code)


@api_view(["GET"])
@permission_classes([AllowAny])
def careers(request):
    """Lista pública de carreras y salones, usada en el formulario de registro."""
    return ok([{
        "id": str(c.id), "nombre": c.nombre, "color": c.color,
        "salones": [{"id": str(s.id), "nombre": s.nombre, "semestre": s.semestre}
                    for s in c.salones.all()],
    } for c in Career.objects.prefetch_related("salones").order_by("nombre")])


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    ser = RegisterSerializer(data=request.data)
    if not ser.is_valid():
        return fail("Datos inválidos", ser.errors, 422)
    user = ser.save()
    # Bootstrapping: mascota única (RN-01), stats e impacto
    Pet.objects.create(usuario=user)
    UserStats.objects.create(usuario=user)
    EnvironmentalStatistics.objects.create(usuario=user)
    logger.info("REGISTRO user=%s", user.email)
    return ok({"user": {"id": str(user.id)}}, "Cuenta creada", 201)


@api_view(["GET", "PUT"])
def me(request):
    if request.method == "GET":
        return ok(ProfileSerializer(request.user).data)
    ser = ProfileSerializer(request.user, data=request.data, partial=True)
    if not ser.is_valid():
        return fail("Datos inválidos", ser.errors, 422)
    ser.save()
    return ok(ser.data, "Perfil actualizado")


@api_view(["POST"])
def face_register(request):
    """Recibe imagen base64, delega al servicio de IA la generación del embedding."""
    image = request.data.get("image")
    if not image:
        return fail("Se requiere el campo image (base64)")
    r = requests.post(f"{settings.AI_SERVICE_URL}/face/embedding", json={"image": image}, timeout=30)
    payload = r.json()
    if not payload.get("success"):
        return fail(payload.get("message", "No se pudo procesar el rostro"), code=422)
    FaceEmbedding.objects.update_or_create(
        usuario=request.user,
        defaults={"embedding": payload["embedding"], "confianza": payload.get("confidence", 1.0)},
    )
    return ok({"registered": True}, "Rostro registrado")


@api_view(["POST"])
@permission_classes([AllowAny])
def face_verify(request):
    """RN-05: la identificación exige superar un umbral de confianza."""
    image = request.data.get("image")
    if not image:
        return fail("Se requiere el campo image (base64)")
    r = requests.post(f"{settings.AI_SERVICE_URL}/face/embedding", json={"image": image}, timeout=30)
    payload = r.json()
    if not payload.get("success"):
        return fail("No se detectó un rostro válido", code=422)

    candidates = list(FaceEmbedding.objects.select_related("usuario").all())
    known = [c.embedding for c in candidates]
    match = requests.post(
        f"{settings.AI_SERVICE_URL}/face/match",
        json={"embedding": payload["embedding"], "known": known},
        timeout=30,
    ).json()
    idx, confidence = match.get("index"), match.get("confidence", 0)
    from apps.gamification.models import get_config
    # Fallback alineado con el valor calibrado en seed_data (confianza=1-distancia;
    # la misma persona en modo real suele dar 0.55-0.70, ver ai-service/routers/face.py).
    umbral = get_config("FACE_THRESHOLD", 0.55)
    if idx is None or confidence < umbral:
        return fail("Usuario no identificado", code=404)
    user = candidates[idx].usuario
    refresh = RefreshToken.for_user(user)
    return ok({
        "user": str(user.id),
        "name": user.first_name,
        "confidence": confidence,
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }, "Usuario identificado")


@api_view(["POST"])
def tutorial_done(request):
    """CU-02: marca el tutorial como visto (solo aparece el primer ingreso)."""
    request.user.tutorial_visto = True
    request.user.save(update_fields=["tutorial_visto"])
    return ok({"tutorial_visto": True}, "Tutorial completado")
