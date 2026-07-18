# EcoVision
Plataforma Inteligente de Reciclaje basada en IA y Gamificación — MVP Hackathon QuipuSoft 2026 (TECSUP).

## Arquitectura
```
React (frontend:5173)
   │
   ▼
Django REST API (backend:8000)  ──►  PostgreSQL (db:5432)
   │
   ▼
Servicio de IA FastAPI (ai-service:9000)
   ├── YOLOv11 (clasificación de residuos)
   ├── Face Recognition (embeddings)
   └── Agente LLM (OpenAI / Gemini)
```

## Levantar el proyecto
```bash
docker compose up --build
```
- Frontend: http://localhost:5173
- API: http://localhost:8000/api/v1/
- Servicio IA (docs): http://localhost:9000/docs
- Admin Django: http://localhost:8000/admin (admin / EcoVision2026#)

## Desarrollo local sin Docker
Backend:
```bash
cd backend && python -m venv venv && venv\Scripts\activate  # PowerShell
pip install -r requirements.txt
python manage.py migrate && python manage.py seed_data && python manage.py runserver
```
Servicio IA:
```bash
cd ai-service && pip install -r requirements.txt
uvicorn main:app --port 9000 --reload
```
Frontend:
```bash
cd frontend && npm install && npm run dev
```

## Nota sobre los modelos de IA
El servicio de IA funciona en **modo mock por defecto** (respuestas simuladas deterministas) para poder demostrar el flujo completo sin GPU. Para activar los modelos reales:
1. `pip install ultralytics face_recognition` en ai-service.
2. Colocar el peso `yolo11n.pt` (o el modelo fine-tuneado en residuos) en `ai-service/models/`.
3. Exportar `AI_MODE=real`.
