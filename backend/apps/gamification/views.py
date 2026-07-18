from datetime import date
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.users.views import ok, fail
from .models import Pet, PetItem, Challenge, UserChallenge, Achievement, UserAchievement, Campaign, UserStats


@api_view(["GET"])
def pet(request):
    from .services import actualizar_estado_mascota, sincronizar_inventario
    p = actualizar_estado_mascota(request.user)
    sincronizar_inventario(request.user)
    equipados = [{"nombre": i.accesorio.nombre, "icono": i.accesorio.icono}
                 for i in request.user.inventario.filter(equipado=True).select_related("accesorio")]
    return ok({"name": p.nombre, "level": p.nivel, "energy": p.energia,
               "happiness": p.felicidad, "state": p.estado, "xp": p.experiencia,
               "accessories": equipados})


@api_view(["GET"])
def pet_inventory(request):
    """Inventario completo: desbloqueados por nivel + bloqueados con requisito."""
    from .services import sincronizar_inventario
    sincronizar_inventario(request.user)
    propios = {i.accesorio_id: i for i in request.user.inventario.select_related("accesorio")}
    data = []
    for item in PetItem.objects.order_by("nivel_requerido"):
        inv = propios.get(item.id)
        data.append({"id": str(item.id), "nombre": item.nombre, "icono": item.icono,
                     "nivel_requerido": item.nivel_requerido,
                     "desbloqueado": inv is not None,
                     "equipado": inv.equipado if inv else False})
    return ok(data)


@api_view(["PUT"])
def pet_accessory(request):
    """Equipa o desequipa un accesorio desbloqueado (13.10)."""
    item_id = request.data.get("item_id")
    inv = request.user.inventario.filter(accesorio_id=item_id).first()
    if not inv:
        return fail("Accesorio no desbloqueado", code=422)
    inv.equipado = not inv.equipado
    inv.save()
    return ok({"equipado": inv.equipado}, "Accesorio actualizado")


@api_view(["GET"])
def ranking_general(request):
    qs = UserStats.objects.select_related("usuario").order_by("-xp")[:20]
    data = [{"pos": i + 1, "name": s.usuario.first_name or s.usuario.email,
             "xp": s.xp, "level": s.nivel} for i, s in enumerate(qs)]
    return ok(data)


@api_view(["GET"])
def ranking_career(request):
    if not request.user.carrera:
        return ok([])
    qs = UserStats.objects.filter(usuario__carrera=request.user.carrera).select_related("usuario").order_by("-xp")[:20]
    return ok([{"pos": i + 1, "name": s.usuario.first_name, "xp": s.xp} for i, s in enumerate(qs)])


@api_view(["GET"])
def ranking_classroom(request):
    if not request.user.salon:
        return ok([])
    qs = UserStats.objects.filter(usuario__salon=request.user.salon).select_related("usuario").order_by("-xp")[:20]
    return ok([{"pos": i + 1, "name": s.usuario.first_name, "xp": s.xp} for i, s in enumerate(qs)])


@api_view(["GET"])
def challenges(request):
    hoy = date.today()
    qs = Challenge.objects.filter(fecha_inicio__lte=hoy, fecha_fin__gte=hoy)
    avances = {uc.reto_id: uc for uc in request.user.retos.all()}
    return ok([{
        "id": str(c.id), "nombre": c.nombre, "descripcion": c.descripcion,
        "objetivo": c.objetivo, "recompensa_xp": c.recompensa_xp,
        "avance": getattr(avances.get(c.id), "avance", 0),
        "completado": getattr(avances.get(c.id), "completado", False),
    } for c in qs])


@api_view(["GET"])
def achievements(request):
    obtenidos = set(request.user.logros.values_list("logro_id", flat=True))
    return ok([{
        "id": str(a.id), "nombre": a.nombre, "icono": a.icono,
        "obtenido": a.id in obtenidos,
    } for a in Achievement.objects.all()])


@api_view(["GET", "POST"])
def campaigns(request):
    if request.method == "POST":
        if request.user.rol != "ADMIN":
            return fail("Solo administradores", code=403)
        c = Campaign.objects.create(
            nombre=request.data["nombre"], meta=request.data["meta"],
            fecha_inicio=request.data["fecha_inicio"], fecha_fin=request.data["fecha_fin"],
            premio=request.data.get("premio", ""),
        )
        return ok({"id": str(c.id)}, "Campaña creada", 201)
    return ok([{"id": str(c.id), "nombre": c.nombre, "meta": c.meta, "avance": c.avance,
                "fecha_fin": str(c.fecha_fin)} for c in Campaign.objects.all()])
