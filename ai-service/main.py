from fastapi import FastAPI
from routers import vision, face, chat
import os

app = FastAPI(title="EcoVision AI Service", version="1.0.0")
app.include_router(vision.router, prefix="/vision", tags=["vision"])
app.include_router(face.router, prefix="/face", tags=["face"])
app.include_router(chat.router, prefix="/chat", tags=["chat"])


@app.on_event("startup")
async def startup():
    import urllib.request, pathlib
    pathlib.Path("models").mkdir(parents=True, exist_ok=True)

    # 1. Intentar configurar YOLOv11 si está habilitado
    ai_mode = os.getenv("AI_MODE", "mock")
    if ai_mode in ("coco", "real"):
        try:
            model_path = pathlib.Path("yolo11n.pt")
            if not model_path.exists():
                print("[EcoVision] Descargando yolo11n.pt...", flush=True)
                urllib.request.urlretrieve(
                    "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt",
                    model_path
                )
                print("[EcoVision] Descarga completa [OK]", flush=True)
            from ultralytics import YOLO
            YOLO(str(model_path))
            print("[EcoVision] Modelo YOLO listo [OK]", flush=True)
        except Exception as e:
            print(f"[EcoVision] YOLO no disponible, usando mock: {e}", flush=True)

    # 2. Descargar MobileNetV2 ONNX y JSON de clases para el clasificador de respaldo
    try:
        net_path = pathlib.Path("models/mobilenetv2-12.onnx")
        json_path = pathlib.Path("models/imagenet_class_index.json")

        if not net_path.exists():
            print("[EcoVision] Descargando MobileNetV2 ONNX (13MB)...", flush=True)
            urllib.request.urlretrieve(
                "https://huggingface.co/onnxmodelzoo/mobilenetv2-12/resolve/main/mobilenetv2-12.onnx",
                net_path
            )
            print("[EcoVision] MobileNetV2 ONNX descargado [OK]", flush=True)

        if not json_path.exists():
            print("[EcoVision] Descargando clases de ImageNet...", flush=True)
            urllib.request.urlretrieve(
                "https://s3.amazonaws.com/deep-learning-models/image-models/imagenet_class_index.json",
                json_path
            )
            print("[EcoVision] Clases de ImageNet descargadas [OK]", flush=True)
    except Exception as e:
        print(f"[EcoVision] Error descargando MobileNetV2 de respaldo: {e}", flush=True)


@app.get("/health")
def health():
    return {"status": "ok", "service": "ecovision-ai"}
