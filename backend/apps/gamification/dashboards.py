"""Dashboards institucionales (13.18): ADMIN ve TECSUP completo,
DOCENTE ve las estadísticas de su salón (actor 2 del SRS)."""
from django.db.models import Sum, Count
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.users.views import ok, fail
from apps.users.models import User
from apps.recycling.models import RecyclingRecord, EnvironmentalStatistics
from .models import UserStats, Campaign


@api_view(["GET"])
def admin_dashboard(request):
    if request.user.rol != "ADMIN":
        return fail("Solo administradores", code=403)

    impacto = EnvironmentalStatistics.objects.aggregate(
        co2=Sum("co2"), agua=Sum("agua"), energia=Sum("energia"), peso=Sum("peso_total"))
    por_material = list(
        RecyclingRecord.objects.values("material__nombre")
        .annotate(total=Count("id"), kilos=Sum("peso")).order_by("-total"))
    por_carrera = list(
        UserStats.objects.exclude(usuario__carrera=None)
        .values("usuario__carrera__nombre").annotate(xp=Sum("xp")).order_by("-xp"))
    return ok({
        "usuarios": User.objects.filter(rol="ESTUDIANTE").count(),
        "reciclajes": RecyclingRecord.objects.count(),
        "peso_total": round(impacto["peso"] or 0, 1),
        "co2": round(impacto["co2"] or 0, 1),
        "agua": round(impacto["agua"] or 0, 1),
        "energia": round(impacto["energia"] or 0, 1),
        "por_material": [{"material": m["material__nombre"], "total": m["total"],
                          "kilos": float(m["kilos"] or 0)} for m in por_material],
        "por_carrera": [{"carrera": c["usuario__carrera__nombre"], "xp": c["xp"]} for c in por_carrera],
        "campanas": [{"nombre": c.nombre, "meta": c.meta, "avance": c.avance}
                     for c in Campaign.objects.all()],
    })


@api_view(["GET"])
def teacher_dashboard(request):
    if request.user.rol not in ("DOCENTE", "ADMIN"):
        return fail("Solo docentes", code=403)
    salon = request.user.salon
    if not salon:
        return fail("El docente no tiene salón asignado", code=422)

    alumnos = UserStats.objects.filter(usuario__salon=salon).select_related("usuario").order_by("-xp")
    impacto = EnvironmentalStatistics.objects.filter(usuario__salon=salon).aggregate(
        co2=Sum("co2"), peso=Sum("peso_total"))
    return ok({
        "salon": salon.nombre,
        "alumnos": alumnos.count(),
        "co2": round(impacto["co2"] or 0, 1),
        "peso_total": round(impacto["peso"] or 0, 1),
        "ranking": [{"pos": i + 1, "name": s.usuario.first_name, "xp": s.xp,
                     "racha": s.racha_dias} for i, s in enumerate(alumnos[:20])],
    })
