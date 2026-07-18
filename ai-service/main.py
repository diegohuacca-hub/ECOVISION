from fastapi import FastAPI
from routers import vision, face, chat
import os

app = FastAPI(title="EcoVision AI Service", version="1.0.0")
app.include_router(vision.router, prefix="/vision", tags=["vision"])
app.include_router(face.router, prefix="/face", tags=["face"])
app.include_router(chat.router, prefix="/chat", tags=["chat"])


@app.on_event("startup")
async def startup():
    ai_mode = os.getenv("AI_MODE", "mock")
    if ai_mode in ("coco", "real"):
        try:
            import urllib.request, pathlib
            model_path = pathlib.Path("yolo11n.pt")
            if not model_path.exists():
                print("[EcoVision] Descargando yolo11n.pt...", flush=True)
                urllib.request.urlretrieve(
                    "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt",
                    model_path
                )
                print("[EcoVision] Descarga completa ✔", flush=True)
            from ultralytics import YOLO
            YOLO(str(model_path))
            print("[EcoVision] Modelo YOLO listo ✔", flush=True)
        except Exception as e:
            print(f"[EcoVision] YOLO no disponible, usando mock: {e}", flush=True)


@app.get("/health")
def health():
    return {"status": "ok", "service": "ecovision-ai"}
