# 🎤 Kit de Pitch — EcoVision (QuipuSoft 2026)

## Deck sugerido (9 diapositivas, ~30 s cada una + demo)

1. **Portada** — EcoVision: "Recicla, juega, transforma TECSUP". Logo tortuga + equipo.
2. **El problema** — 4 datos duros del Cap. 2: mala clasificación, cero incentivos, información dispersa, sin métricas de impacto. Foto de un contenedor mal usado del campus.
3. **La solución (30 segundos)** — "Una plataforma donde la IA identifica tu residuo con la cámara, un agente te enseña, y una mascota virtual convierte el hábito en juego."
4. **DEMO EN VIVO** (3 min, ver guion abajo).
5. **Cómo funciona** — Diagrama: React → Django REST → FastAPI (YOLOv11 + Face Recognition + LLM) → PostgreSQL. Destacar: microservicio de IA independiente, escalable.
6. **Cumplimiento de bases** — La tabla del Cap. 8 tal cual: Agente IA ✓, Visión ✓, Gamificación ✓, Personalización ✓, Impacto ✓, Inclusividad ✓, Escalabilidad ✓, Factibilidad ✓.
7. **Impacto medible** — Dashboard institucional: kilos, CO₂, agua, competencia entre carreras. "No es una app de reciclaje, es un sistema de métricas ambientales."
8. **Escalabilidad** — Pirámide del Cap. 9: TECSUP → institutos → universidades → empresas → municipalidades. Costo marginal ~0 (open source + VPS).
9. **Cierre** — "El reciclaje no falla por falta de conciencia, falla por falta de motivación. EcoVision la crea." + QR a la app.

## Guion de demo (3 minutos, desde el celular)

| Min | Acción | Frase clave |
|-----|--------|-------------|
| 0:00 | Abrir la PWA instalada en el celular | "Esto no es un mockup, está desplegado y lo pueden usar ahora" |
| 0:20 | Tutorial (mostrar 2 pasos, saltar) | "Inclusivo desde el primer ingreso" |
| 0:40 | Kiosco: identificación facial | "Sin contraseñas en el punto de reciclaje" |
| 1:10 | **Reciclar una botella REAL** con la cámara | "YOLOv11 en vivo: PET, contenedor amarillo" |
| 1:40 | Toast de insignia + mascota gana energía | "Aquí está el gancho psicológico" |
| 2:00 | Preguntar al agente: "¿dónde boto una pila?" | "Responde con datos reales de la institución, nunca inventa (RN-10)" |
| 2:30 | Dashboard institucional (cuenta admin) | "Esto es lo que TECSUP obtiene: métricas, no promesas" |

**Plan B**: video de 90 s grabado previamente por si falla el WiFi/cámara. Grabarlo ANTES del evento.

## Preguntas probables del jurado

- **"¿Cómo evitan trampas?"** → Triple validación: cooldown antiduplicado (RN-03), evidencia fotográfica guardada de cada reciclaje, e identificación facial con umbral configurable. Roadmap: peso real con SmartBins.
- **"¿Qué precisión tiene el modelo?"** → Modo COCO preentrenado hoy; modelo fine-tuneado con TACO (mostrar mAP del notebook). El sistema degrada elegante: si el modelo falla, la demo nunca se rompe.
- **"¿Cuánto cuesta operar?"** → VPS de ~$10/mes + modelos open source. El LLM es opcional (fallback por reglas). Escalar a otra institución = agregar filas, no servidores.
- **"¿Privacidad del reconocimiento facial?"** → No guardamos fotos: solo embeddings numéricos irreversibles, con consentimiento en el registro. Umbral y datos administrables.
- **"¿Por qué ganarían?"** → Somos el único equipo con: sistema desplegado en producción, tests automatizados con CI, y arquitectura de microservicios documentada en un SRS/SAD completo.

## Checklist del día
- [ ] Video plan B en el celular (sin depender de internet)
- [ ] Cuenta admin y cuenta estudiante ya creadas con datos bonitos
- [ ] Botella PET limpia + lata + pila para la demo física
- [ ] Celular con la PWA instalada y brillo al máximo
- [ ] `docker compose ps` verde en el VPS 1 hora antes
