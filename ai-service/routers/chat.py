import os
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()
OPENAI_KEY = os.getenv("OPENAI_API_KEY", "")

SYSTEM_PROMPT = """Eres EcoVision, el agente educativo de reciclaje de TECSUP.
Respondes en español peruano, breve (máx 3 oraciones), motivador y con emojis moderados.
Regla RN-10: NUNCA inventes datos institucionales. Usa EXCLUSIVAMENTE la base de
conocimientos y el contexto del usuario que recibes en cada mensaje. Si no tienes
el dato, dilo honestamente y sugiere preguntar a la administración."""


class ChatIn(BaseModel):
    message: str
    context: dict = {}       # datos del usuario (nivel, xp, impacto...)
    knowledge: dict = {}     # base de conocimientos institucional desde PostgreSQL
    history: list = []       # [{"pregunta": "...", "respuesta": "..."}] últimos turnos


@router.post("")
def chat(body: ChatIn):
    if OPENAI_KEY:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_KEY)
        messages = [{"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "system", "content": f"BASE DE CONOCIMIENTOS (única fuente válida): {body.knowledge}"},
                    {"role": "system", "content": f"CONTEXTO DEL USUARIO: {body.context}"}]
        for turn in body.history[-5:]:
            messages.append({"role": "user", "content": turn["pregunta"]})
            messages.append({"role": "assistant", "content": turn["respuesta"]})
        messages.append({"role": "user", "content": body.message})
        r = client.chat.completions.create(model="gpt-4o-mini", messages=messages, max_tokens=250)
        return {"response": r.choices[0].message.content}

    # Fallback por reglas usando la base de conocimientos real
    m = body.message.lower()
    ctx, kb = body.context, body.knowledge
    materiales = kb.get("materiales", {})

    for nombre, contenedor in materiales.items():
        if nombre.lower() in m or (nombre == "PET" and ("botella" in m or "plástico" in m)):
            return {"response": f"El material {nombre} va en el contenedor {contenedor} ♻️."}
    if "caja" in m or "pizza" in m or "papel" in m:
        return {"response": f"El papel y cartón van al contenedor {materiales.get('Papel', 'azul')}. Si tiene grasa, esa parte no se recicla."}
    if "batería" in m or "pila" in m or "electrónic" in m:
        return {"response": f"Los electrónicos van al contenedor {materiales.get('Electrónicos', 'gris')} / punto RAEE del campus."}
    if "reto" in m or "desafío" in m:
        retos = kb.get("retos_activos", [])
        if retos:
            r = retos[0]
            return {"response": f"🎯 Reto activo: {r['nombre']} — {r['descripcion']} (recompensa {r['xp']} XP). ¡Llevas {r.get('avance', 0)}/{r['objetivo']}!"}
        return {"response": "No hay retos activos ahora mismo. ¡Vuelve pronto!"}
    if "campaña" in m:
        cs = kb.get("campanas_activas", [])
        return {"response": f"📢 Campaña activa: {cs[0]['nombre']}, avance {cs[0]['avance']}/{cs[0]['meta']}." if cs else "No hay campañas activas por ahora."}
    if "ranking" in m or "posición" in m or "puesto" in m:
        return {"response": f"🏆 Estás en el puesto #{ctx.get('ranking_pos', '?')} de TECSUP con {ctx.get('xp', 0)} XP. ¡Sigue reciclando para subir!"}
    if "impacto" in m or "co2" in m or "co₂" in m:
        return {"response": f"🌍 Has evitado {ctx.get('co2', 0)} kg de CO₂ y ahorrado {ctx.get('agua', 0)} L de agua, {ctx.get('nombre', 'EcoHéroe')}."}
    if "nivel" in m or "punto" in m or "xp" in m:
        return {"response": f"⚡ Nivel {ctx.get('nivel', 1)} con {ctx.get('xp', 0)} XP y racha de {ctx.get('racha', 0)} días 🔥."}
    return {"response": f"¡Hola {ctx.get('nombre', '')}! Pregúntame dónde va cada residuo, tus retos, campañas, ranking o tu impacto ambiental 🌱."}
