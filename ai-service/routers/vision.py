"""Detección con 3 modos: mock | coco | real"""
import base64, hashlib, os
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()
AI_MODE = os.getenv("AI_MODE", "mock")
CLASSES = ["PET", "Papel", "Cartón", "Vidrio", "Lata", "Electrónicos"]

# Mapeo COCO → EcoVision (nombres exactos que usa yolo11n)
COCO_MAP = {
    # Plástico / PET
    "bottle": "PET",
    # Vidrio
    "cup": "Vidrio",
    "wine glass": "Vidrio",
    "vase": "Vidrio",
    # Papel
    "book": "Papel",
    # Electrónicos
    "laptop": "Electrónicos",
    "cell phone": "Electrónicos",
    "keyboard": "Electrónicos",
    "mouse": "Electrónicos",
    "tv": "Electrónicos",
    "remote": "Electrónicos",
    "microwave": "Electrónicos",
    # Lata (aproximaciones disponibles en COCO)
    "bowl": "Lata",
    "can": "Lata",
    # Cartón (aproximaciones)
    "suitcase": "Cartón",
    "backpack": "Cartón",
}

_model = None

def _load_model():
    global _model
    if _model is None:
        from ultralytics import YOLO
        path = "models/ecovision_yolo.pt" if AI_MODE == "real" else "yolo11n.pt"
        _model = YOLO(path)
    return _model


class ImageIn(BaseModel):
    image: str


def _mock(image: str):
    h = int(hashlib.md5(image.encode()).hexdigest(), 16)
    return {"success": True, "material": CLASSES[h % len(CLASSES)],
            "confidence": round(0.85 + (h % 14) / 100, 2), "mode": "mock"}


@router.post("/detect")
def detect(body: ImageIn):
    if AI_MODE in ("real", "coco"):
        try:
            import numpy as np, cv2
            raw = base64.b64decode(body.image.split(",")[-1])
            img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                return {"success": False, "message": "Imagen inválida o vacía"}

            results = _load_model()(img, verbose=False, conf=0.25)[0]

            # Log de todas las detecciones para diagnóstico
            todas = [(results.names[int(b.cls)], round(float(b.conf), 2))
                     for b in results.boxes]
            print(f"[YOLO] detectadas: {todas}", flush=True)

            if not len(results.boxes):
                return {"success": False,
                        "message": "No detecté ningún objeto. Acerca el residuo más a la cámara y busca buena luz."}

            # Buscar la mejor detección que esté en el mapeo
            mapeadas = [(results.names[int(b.cls)], float(b.conf))
                        for b in results.boxes if results.names[int(b.cls)] in COCO_MAP]

            if not mapeadas:
                detectadas_str = ", ".join([f"'{n}'" for n, _ in todas[:3]])
                return {"success": False,
                        "message": f"Vi {detectadas_str} pero no son residuos reciclables conocidos. "
                                   f"Prueba con una botella, libro, celular o vaso."}

            mejor_label, mejor_conf = max(mapeadas, key=lambda x: x[1])
            material = COCO_MAP[mejor_label]

            return {"success": True, "material": material,
                    "confidence": round(mejor_conf, 3),
                    "mode": AI_MODE, "raw_label": mejor_label}

        except Exception as e:
            print(f"[vision] error: {e}", flush=True)
            return _mock(body.image)

    return _mock(body.image)


@router.get("/classes")
def classes():
    """Endpoint de diagnóstico: muestra todas las clases COCO disponibles."""
    try:
        model = _load_model()
        return {"coco_classes": list(model.names.values()),
                "mapped": list(COCO_MAP.keys())}
    except Exception as e:
        return {"error": str(e)}
