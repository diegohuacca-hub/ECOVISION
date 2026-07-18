import requests
from datetime import date, timedelta
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.users.views import ok, fail
from apps.recycling.models import Material
from apps.gamification.models import Challenge, UserChallenge, Campaign, UserStats
from .models import ChatHistory, Recommendation


def _knowledge_base(user):
    """RN-10: base de conocimientos institucional real desde PostgreSQL."""
    hoy = date.today()
    materiales = {m.nombre: m.color_contenedor for m in Material.objects.all()}
    avances = {uc.reto_id: uc.avance for uc in user.retos.all()}
    retos = [{
        "nombre": c.nombre, "descripcion": c.descripcion, "objetivo": c.objetivo,
        "xp": c.recompensa_xp, "avance": avances.get(c.id, 0),
    } for c in Challenge.objects.filter(fecha_inicio__lte=hoy, fecha_fin__gte=hoy)]
    campanas = [{"nombre": c.nombre, "meta": c.meta, "avance": c.avance}
                for c in Campaign.objects.filter(fecha_inicio__lte=hoy, fecha_fin__gte=hoy)]
    return {"institucion": "TECSUP", "materiales": materiales,
            "retos_activos": retos, "campanas_activas": campanas}


def _ranking_pos(user):
    return UserStats.objects.filter(xp__gt=user.stats.xp).count() + 1


@api_view(["POST"])
def chat(request):
    message = request.data.get("message", "").strip()
    if not message:
        return fail("Mensaje vacío")

    stats = request.user.stats
    impacto = request.user.impacto
    context = {
        "nombre": request.user.first_name,
        "carrera": request.user.carrera.nombre if request.user.carrera else None,
        "nivel": stats.nivel, "xp": stats.xp, "racha": stats.racha_dias,
        "ranking_pos": _ranking_pos(request.user),
        "co2": round(impacto.co2, 2), "agua": round(impacto.agua, 1),
        "total_reciclajes": request.user.reciclajes.count(),
    }
    # Memoria multi-turno: últimos 5 intercambios
    history = [{"pregunta": h.pregunta, "respuesta": h.respuesta}
               for h in reversed(request.user.conversaciones.all()[:5])]

    try:
        r = requests.post(f"{settings.AI_SERVICE_URL}/chat", json={
            "message": message, "context": context,
            "knowledge": _knowledge_base(request.user), "history": history,
        }, timeout=60)
        respuesta = r.json().get("response", "Lo siento, no pude procesar tu pregunta.")
    except requests.RequestException:
        respuesta = "El agente está temporalmente fuera de servicio. Intenta de nuevo en un momento."
    ChatHistory.objects.create(usuario=request.user, pregunta=message, respuesta=respuesta)
    return ok({"response": respuesta})


@api_view(["GET"])
def recommendations(request):
    """Genera recomendaciones (11.9) y las PERSISTE en la tabla Recommendation."""
    hoy = date.today()
    generadas = []
    stats = request.user.stats
    if stats.ultimo_reciclaje and (hoy - stats.ultimo_reciclaje) > timedelta(days=7):
        generadas.append(("¡Te extrañamos!", "Hace más de una semana que no reciclas. Completa el reto semanal."))
    materiales = set(request.user.reciclajes.values_list("material__nombre", flat=True))
    if materiales and materiales <= {"PET", "Plástico"}:
        generadas.append(("Diversifica", "Reciclas principalmente plástico. Esta semana intenta papel o vidrio."))
    pos = _ranking_pos(request.user)
    if 1 < pos <= 5:
        arriba = UserStats.objects.filter(xp__gt=stats.xp).order_by("xp").first()
        if arriba:
            generadas.append(("¡Casi en la cima!", f"Estás a solo {arriba.xp - stats.xp} XP del puesto #{pos - 1}."))
    if not generadas:
        generadas.append(("¡Sigue así!", f"Llevas {stats.racha_dias} días de racha. Tu mascota está feliz."))

    for titulo, desc in generadas:
        if not Recommendation.objects.filter(usuario=request.user, titulo=titulo, fecha__date=hoy).exists():
            Recommendation.objects.create(usuario=request.user, titulo=titulo, descripcion=desc)

    recs = Recommendation.objects.filter(usuario=request.user, fecha__date=hoy)
    return ok([{"title": r.titulo, "description": r.descripcion} for r in recs])
