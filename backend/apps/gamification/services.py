"""Degradación lazy de la mascota: se calcula al consultarla,
según los días sin reciclar (sin necesidad de tareas cron para el MVP)."""
from datetime import date
from .models import Pet


def actualizar_estado_mascota(usuario) -> Pet:
    pet, _ = Pet.objects.get_or_create(usuario=usuario)
    stats = getattr(usuario, "stats", None)
    ultimo = stats.ultimo_reciclaje if stats else None
    dias = (date.today() - ultimo).days if ultimo else 999

    if dias <= 1:
        return pet  # activo: conserva su estado actual (FELIZ/EVOLUCIONADA)

    # RN-09: la energía nunca es negativa
    pet.energia = max(0, pet.energia - (dias - 1) * 15)
    pet.felicidad = max(0, pet.felicidad - (dias - 1) * 10)
    if dias >= 7:
        pet.estado = Pet.Estado.ENFERMA
    elif dias >= 4:
        pet.estado = Pet.Estado.TRISTE
    elif dias >= 2:
        pet.estado = Pet.Estado.HAMBRIENTA
    pet.save()
    return pet


def sincronizar_inventario(usuario):
    """Desbloquea automáticamente los accesorios cuyo nivel requerido ya se alcanzó."""
    from .models import Inventory, PetItem, UserStats
    stats, _ = UserStats.objects.get_or_create(usuario=usuario)
    for item in PetItem.objects.filter(nivel_requerido__lte=stats.nivel):
        Inventory.objects.get_or_create(usuario=usuario, accesorio=item)
