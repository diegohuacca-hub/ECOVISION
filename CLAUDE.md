# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

EcoVision — an AI + gamification recycling platform built for the QuipuSoft 2026 (TECSUP) hackathon. Students scan waste with a camera, an AI classifies it, points/XP/a virtual pet reward the habit, and institutional dashboards track environmental impact (CO₂, water, energy saved).

Code, comments, model fields, and API responses are in Spanish (matching the SRS/SAD spec this project implements — look for `RN-XX` references, e.g. `RN-03` antiduplicado, `RN-07` impacto ambiental, `RN-09` energía de mascota, and section numbers like `13.23`, `12.24`; these trace back to the hackathon's requirements doc and explain *why* code is structured a certain way).

## Architecture

Three services, each independently deployable, wired together by `docker-compose.yml`:

```
React (frontend :5173, nginx in prod)
   │  axios → /api/v1
   ▼
Django REST API (backend :8000) ──► PostgreSQL (db :5432)
   │  requests → AI_SERVICE_URL
   ▼
FastAPI AI service (ai-service :9000)
   ├── /vision  — YOLOv11 waste classification
   ├── /face    — face_recognition embeddings (kiosk login, no passwords)
   └── /chat    — LLM agent (OpenAI) with rule-based fallback
```

**The Django backend is the only service that talks to Postgres.** The AI service is stateless — it never touches the database; it receives context (knowledge base, user stats) in the request body from Django and returns predictions. Django proxies to the AI service via plain `requests` calls (see `apps/recycling/views.py:detect`, `apps/users/views.py:face_register`/`face_verify`, `apps/ai_integration/views.py:chat`) and always degrades gracefully if the AI service is unreachable (503 / canned fallback message), never a hard crash.

### AI service modes (`AI_MODE` env var: `mock` | `coco` | `real`)

- `mock`: deterministic hash-based fake responses, no ML dependencies needed — used to demo the full flow without a GPU.
- `coco`: real YOLOv11 (`yolo11n.pt`, auto-downloaded on startup) using the stock COCO class set, remapped to recycling categories via `COCO_MAP` in `ai-service/routers/vision.py`.
- `real`: a fine-tuned model expected at `ai-service/models/ecovision_yolo.pt` (see `ai-service/train_yolo.py` / `train_yolo_colab.ipynb` for training).

Face recognition follows a similar pattern: real embeddings via `face_recognition` when available, otherwise a deterministic mock vector — the router never throws, it downgrades. Vision/face routers always catch model errors internally and fall back rather than propagating exceptions.

### Backend app boundaries (`backend/apps/`)

- `users` — auth (JWT via simplejwt), registration, profile, face registration/verification. `User` is a custom `AbstractUser` keyed by UUID with `email` as `USERNAME_FIELD`.
- `recycling` — `Material`, `EnvironmentalFactor` (CO₂/water/energy conversion, admin-configurable, never hardcoded — RN-07), `RecyclingRecord`. `services.registrar_reciclaje()` is the core business transaction (see below). Also owns admin CRUD endpoints (`admin_api.py`) for materials, factors, challenges, config.
- `gamification` — `Pet`, `Level`, `Challenge`/`UserChallenge`, `Achievement`/`UserAchievement`, `Campaign`, `UserStats` (XP/level/streak — ranking source of truth), `Configuration` (admin-tunable key/value params, read via `get_config(key, default)` with safe fallback). `services.actualizar_estado_mascota()` lazily degrades the pet's energy/happiness based on days since last recycle — computed on read, no cron job needed for the MVP.
- `ai_integration` — chat endpoint that assembles a knowledge base (materials, active challenges/campaigns from Postgres — the LLM must never invent institutional data, RN-10) and forwards it plus short conversation history to the AI service; persists `ChatHistory` and generated `Recommendation`s.

**Core business logic lives in `services.py` files, not in views.** `apps/recycling/services.py:registrar_reciclaje()` is the single transactional entry point that, given a user + material + weight, in one `@transaction.atomic` block: enforces the RN-03 cooldown (via `select_for_update`), creates the `RecyclingRecord`, updates XP/level/streak, updates the pet, updates environmental impact from `EnvironmentalFactor`, advances active challenges and campaigns, and grants achievements. When touching recycling/gamification flows, extend this function rather than duplicating steps in a view.

Views follow a uniform envelope: `ok(data, message, code)` / `fail(message, errors, code)` helpers (defined in `apps/users/views.py`, imported elsewhere) wrapping DRF's `Response` — `{"success": bool, "message": str, "data"/"errors": ...}`. New endpoints should return through these helpers for frontend consistency.

Admin-only endpoints check `request.user.rol == "ADMIN"` inline via a local `_solo_admin()` helper (see `admin_api.py`, `gamification/dashboards.py`) rather than DRF permission classes — follow that pattern for new admin routes.

Institutional dashboards are role-scoped, not a single endpoint: `gamification/dashboards.py:admin_dashboard` aggregates all of TECSUP (ADMIN only), while `teacher_dashboard` scopes to the requesting DOCENTE's own `salon` (404/422 if they have none assigned). Same pattern for rankings — `ranking_general` vs `ranking_career`/`ranking_classroom`.

### Frontend (`frontend/src`)

Plain React + react-router, no state management library — page components (`src/pages/*.jsx`) call the API directly via `src/api/client.js` (axios instance with JWT bearer + silent refresh-token interceptor) and hold local state. Route guards are simple wrapper components in `App.jsx` (`Protected`, `TutorialGate`) rather than a routing framework feature.

`api/client.js` uses a relative baseURL (`/api/v1`), not an absolute host — in production the frontend's own nginx (`frontend/nginx.conf`) reverse-proxies `location /api/ -> backend:8000`, so frontend and API are same-origin behind one nginx. Don't hardcode an absolute backend URL in frontend code.

## Commands

### Run everything (Docker)
```bash
docker compose up --build
```
Frontend `:5173`, API `:8000/api/v1/`, AI service docs `:9000/docs`, Django admin `:8000/admin` (admin / EcoVision2026#).

### Backend (no Docker)
```bash
cd backend
python -m venv venv && venv\Scripts\activate   # PowerShell
pip install -r requirements.txt
python manage.py migrate && python manage.py seed_data && python manage.py runserver
```
Run tests (SQLite, matches CI):
```bash
cd backend && python manage.py test -v 2
```
Run a single test case/method:
```bash
python manage.py test apps.recycling.tests.RecyclingServiceTests.test_antiduplicado_rn03
```
`seed_data` (`apps/recycling/management/commands/seed_data.py`) seeds materials, environmental factors, an admin user, levels, etc. — tests call it in `setUpTestData()`, and it's required before manual local testing too.

### AI service (no Docker)
```bash
cd ai-service
pip install -r requirements.txt
uvicorn main:app --port 9000 --reload
```
Set `AI_MODE=mock|coco|real` as needed; defaults to `mock` when unset locally (docker-compose defaults to `coco`).

### Frontend (no Docker)
```bash
cd frontend
npm install
npm run dev       # dev server
npm run build     # production build (also what CI runs)
```

### CI (`.github/workflows/ci.yml`)
Two independent jobs: `backend` runs `python manage.py test -v 2` against SQLite; `frontend` runs `npm install && npm run build`. No lint step is currently configured.

## Deployment

`deploy/DEPLOY.md` documents the actual VPS deployment (plain `docker compose up --build -d` behind host nginx, not the frontend container's nginx, with certbot for TLS). Key constraint: **the browser camera API only works over HTTPS off `localhost`**, so any real device demo requires the domain + certbot step, not just `docker compose up`. Only ports 80/443 are meant to be exposed externally (via `deploy/nginx-ecovision.conf`) — Postgres/backend/ai-service/frontend container ports stay internal to the Docker network.

## Notes for changes

- Environmental conversion factors and gamification thresholds (cooldown, face-match threshold, etc.) are meant to be admin-configurable data (`EnvironmentalFactor`, `Configuration`), not constants — don't hardcode new tunable values in code if they belong in one of these tables.
- The chat agent's system prompt hard-forbids inventing institutional facts (RN-10); any change to `ai-service/routers/chat.py` must keep responses grounded in the `knowledge` payload built server-side in `apps/ai_integration/views.py:_knowledge_base`.
- `features/reciclaje.feature` documents expected behavior in Gherkin — useful as an acceptance-criteria reference when changing recycling/gamification flows, even though it isn't wired to an automated runner.
