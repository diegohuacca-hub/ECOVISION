"""Endpoints de administración (13.20). Solo rol ADMIN puede escribir."""
from django.db import transaction
from rest_framework.decorators import api_view
from apps.users.views import ok, fail
from apps.users.models import Career, Classroom, User
from apps.gamification.models import Challenge, Configuration
from .models import Material, EnvironmentalFactor


def _solo_admin(user):
    return user.rol == "ADMIN"


@api_view(["GET", "POST"])
def materials(request):
    if request.method == "GET":
        return ok([{
            "id": str(m.id), "nombre": m.nombre, "tipo": m.tipo,
            "color_contenedor": m.color_contenedor, "puntos_base": m.puntos_base,
            "factor": {"co2": m.factor.co2_kg, "agua": m.factor.agua_l,
                       "energia": m.factor.energia_kwh} if hasattr(m, "factor") else None,
        } for m in Material.objects.select_related("factor")])
    if not _solo_admin(request.user):
        return fail("Solo administradores", code=403)
    # RN-07: el impacto ambiental es siempre automático, así que un material
    # no puede existir sin su factor de conversión (co2/agua/energía).
    try:
        co2_kg = float(request.data["co2_kg"])
        agua_l = float(request.data["agua_l"])
        energia_kwh = float(request.data["energia_kwh"])
        assert co2_kg > 0 and agua_l > 0 and energia_kwh > 0
    except (KeyError, TypeError, ValueError, AssertionError):
        return fail(
            "co2_kg, agua_l y energia_kwh son obligatorios y deben ser mayores que cero (RN-07, 12.27)",
            code=422,
        )
    with transaction.atomic():
        m = Material.objects.create(
            nombre=request.data["nombre"], tipo=request.data.get("tipo", ""),
            color_contenedor=request.data.get("color_contenedor", "gris"),
            puntos_base=int(request.data.get("puntos_base", 10)))
        EnvironmentalFactor.objects.create(
            material=m, co2_kg=co2_kg, agua_l=agua_l, energia_kwh=energia_kwh)
    return ok({"id": str(m.id)}, "Material creado", 201)


@api_view(["PUT", "DELETE"])
def material_detail(request, pk):
    if not _solo_admin(request.user):
        return fail("Solo administradores", code=403)
    m = Material.objects.filter(pk=pk).first()
    if not m:
        return fail("Material no encontrado", code=404)
    if request.method == "DELETE":
        m.delete()
        return ok(message="Material eliminado")
    for campo in ("nombre", "tipo", "color_contenedor", "puntos_base"):
        if campo in request.data:
            setattr(m, campo, request.data[campo])
    m.save()
    return ok(message="Material actualizado")


@api_view(["GET", "PUT"])
def environmental_factors(request):
    if request.method == "GET":
        return ok([{
            "material_id": str(f.material_id), "material": f.material.nombre,
            "co2_kg": f.co2_kg, "agua_l": f.agua_l, "energia_kwh": f.energia_kwh,
        } for f in EnvironmentalFactor.objects.select_related("material")])
    if not _solo_admin(request.user):
        return fail("Solo administradores", code=403)
    material = Material.objects.filter(pk=request.data.get("material_id")).first()
    if not material:
        return fail("Material no encontrado", code=404)

    # Upsert en vez de exigir que ya exista: repara materiales que por alguna
    # vía externa (fixtures, admin de Django) hayan quedado sin factor (RN-07).
    existe = hasattr(material, "factor")
    campos = ("co2_kg", "agua_l", "energia_kwh")
    if not existe and not all(c in request.data for c in campos):
        return fail("Material sin factor: co2_kg, agua_l y energia_kwh son obligatorios (RN-07)", code=422)

    valores = {}
    for campo in campos:
        if campo in request.data:
            try:
                valor = float(request.data[campo])
            except (TypeError, ValueError):
                return fail(f"{campo} inválido", code=422)
            if valor <= 0:
                return fail("Los factores deben ser mayores que cero (12.27)", code=422)
            valores[campo] = valor

    f = material.factor if existe else EnvironmentalFactor(material=material)
    for campo, valor in valores.items():
        setattr(f, campo, valor)
    f.save()
    return ok(message="Factor actualizado")


@api_view(["POST"])
def create_challenge(request):
    if not _solo_admin(request.user):
        return fail("Solo administradores", code=403)
    tipo = request.data.get("tipo", "CANTIDAD")
    if tipo not in ("CANTIDAD", "PESO"):
        return fail("Tipo de reto inválido (CANTIDAD o PESO)", code=422)
    material = Material.objects.filter(nombre__iexact=request.data.get("material", "")).first()
    c = Challenge.objects.create(
        nombre=request.data["nombre"], descripcion=request.data.get("descripcion", ""),
        objetivo=int(request.data["objetivo"]), tipo=tipo,
        material=material, fecha_inicio=request.data["fecha_inicio"],
        fecha_fin=request.data["fecha_fin"],
        recompensa_xp=int(request.data.get("recompensa_xp", 100)))
    return ok({"id": str(c.id)}, "Reto creado", 201)


@api_view(["GET"])
def admin_users(request):
    if not _solo_admin(request.user):
        return fail("Solo administradores", code=403)
    return ok([{
        "id": str(u.id), "nombre": f"{u.first_name} {u.last_name}".strip(),
        "email": u.email, "rol": u.rol,
        "carrera_id": str(u.carrera_id) if u.carrera_id else None,
        "carrera": u.carrera.nombre if u.carrera else None,
        "salon_id": str(u.salon_id) if u.salon_id else None,
        "salon": u.salon.nombre if u.salon else None,
    } for u in User.objects.select_related("carrera", "salon").order_by("email")])


@api_view(["PUT"])
def admin_user_update(request, pk):
    """Permite al admin cambiar el rol y/o asignar carrera/salón de un usuario."""
    if not _solo_admin(request.user):
        return fail("Solo administradores", code=403)
    user = User.objects.filter(pk=pk).first()
    if not user:
        return fail("Usuario no encontrado", code=404)

    if "rol" in request.data:
        rol = request.data.get("rol")
        if rol not in ("ESTUDIANTE", "DOCENTE", "ADMIN"):
            return fail("Rol inválido", code=422)
        user.rol = rol

    if "carrera_id" in request.data:
        carrera_id = request.data.get("carrera_id") or None
        if carrera_id and not Career.objects.filter(pk=carrera_id).exists():
            return fail("Carrera no encontrada", code=422)
        user.carrera_id = carrera_id
        if not carrera_id:
            user.salon_id = None  # sin carrera no puede haber salón

    if "salon_id" in request.data:
        salon_id = request.data.get("salon_id") or None
        salon = Classroom.objects.filter(pk=salon_id).first() if salon_id else None
        if salon_id and not salon:
            return fail("Salón no encontrado", code=422)
        if salon and salon.carrera_id != (user.carrera_id):
            return fail("El salón no pertenece a la carrera del usuario", code=422)
        user.salon_id = salon_id

    user.save()
    return ok(message="Usuario actualizado")


@api_view(["GET", "PUT"])
def admin_config(request):
    if not _solo_admin(request.user):
        return fail("Solo administradores", code=403)
    if request.method == "GET":
        return ok([{"clave": c.clave, "valor": c.valor, "descripcion": c.descripcion}
                   for c in Configuration.objects.all()])
    c = Configuration.objects.filter(clave=request.data.get("clave")).first()
    if not c:
        return fail("Clave no encontrada", code=404)
    c.valor = str(request.data.get("valor"))
    c.save()
    return ok(message=f"{c.clave} actualizado a {c.valor}")
