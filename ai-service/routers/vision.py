"""Detección con 3 modos: mock | coco | real"""
import base64, hashlib, os
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()
AI_MODE = os.getenv("AI_MODE", "mock")
CLASSES = ["PET", "Papel", "Lata"]

# Mapeo COCO → EcoVision (nombres exactos que usa yolo11n)
COCO_MAP = {
    # Plástico / PET
    "bottle": "PET",
    # Papel
    "book": "Papel",
    # Lata
    "bowl": "Lata",
    "can": "Lata",
}

_model = None
_net = None
_classes = None

def _load_model():
    global _model
    if _model is None:
        from ultralytics import YOLO
        path = "models/ecovision_yolo.pt" if AI_MODE == "real" else "yolo11n.pt"
        _model = YOLO(path)
    return _model


def _load_mobilenet():
    global _net, _classes
    if _net is None:
        try:
            import cv2, json
            model_path = "models/mobilenetv2-12.onnx"
            json_path = "models/imagenet_class_index.json"
            if os.path.exists(model_path) and os.path.exists(json_path):
                _net = cv2.dnn.readNetFromONNX(model_path)
                with open(json_path, "r", encoding="utf-8") as f:
                    raw_classes = json.load(f)
                    # El formato de Keras es index -> [synset, class_name]
                    _classes = {int(k): v[1].lower() for k, v in raw_classes.items()}
                print("[EcoVision] MobileNetV2 ONNX cargado en OpenCV DNN [OK]", flush=True)
        except Exception as e:
            print(f"[EcoVision] Error al cargar MobileNetV2: {e}", flush=True)
    return _net, _classes


class ImageIn(BaseModel):
    image: str


def _mock(image: str):
    try:
        import cv2, numpy as np
        raw = base64.b64decode(image.split(",")[-1])
        img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_GRAYSCALE)
        if img is not None:
            # Reducir a 8x8 para filtrar ruido y dar una firma estable
            tiny = cv2.resize(img, (8, 8), interpolation=cv2.INTER_AREA)
            # Cuantizar para agrupar colores similares
            tiny = (tiny // 32) * 32
            data_to_hash = tiny.tobytes()
        else:
            data_to_hash = image.encode()
    except Exception:
        data_to_hash = image.encode()

    h = int(hashlib.md5(data_to_hash).hexdigest(), 16)
    return {"success": True, "material": CLASSES[h % len(CLASSES)],
            "confidence": round(0.85 + (h % 14) / 100, 2), "mode": "mock"}


@router.post("/detect")
def detect(body: ImageIn):
    # Cargar MobileNetV2 (de respaldo)
    net, classes = _load_mobilenet()

    # 1. Intentar correr YOLOv11 si está habilitado
    if AI_MODE in ("real", "coco"):
        try:
            import numpy as np, cv2
            raw = base64.b64decode(body.image.split(",")[-1])
            img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if img is not None:
                results = _load_model()(img, verbose=False, conf=0.25)[0]
                todas = [(results.names[int(b.cls)], round(float(b.conf), 2))
                         for b in results.boxes]
                print(f"[YOLO] detectadas: {todas}", flush=True)

                if len(results.boxes):
                    mapeadas = [(results.names[int(b.cls)], float(b.conf))
                                for b in results.boxes if results.names[int(b.cls)] in COCO_MAP]
                    if mapeadas:
                        mejor_label, mejor_conf = max(mapeadas, key=lambda x: x[1])
                        material = COCO_MAP[mejor_label]
                        return {"success": True, "material": material,
                                "confidence": round(mejor_conf, 3),
                                "mode": AI_MODE, "raw_label": mejor_label}
        except Exception as e:
            print(f"[YOLO] fallo: {e}, intentando MobileNetV2 de respaldo", flush=True)

    # 2. Correr MobileNetV2 de respaldo en OpenCV DNN
    if net is not None and classes is not None:
        try:
            import numpy as np, cv2
            raw = base64.b64decode(body.image.split(",")[-1])
            img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if img is not None:
                # Normalización estándar para MobileNetV2
                blob = cv2.dnn.blobFromImage(img, scalefactor=1.0/255.0, size=(224, 224), swapRB=True, crop=False)
                mean = np.array([0.485, 0.456, 0.406]).reshape(1, 3, 1, 1)
                std = np.array([0.229, 0.224, 0.225]).reshape(1, 3, 1, 1)
                blob = (blob - mean) / std

                net.setInput(blob)
                preds = net.forward()
                idx = int(np.argmax(preds[0]))
                label = classes[idx]

                # Aplicar Softmax para obtener confianza real 0-1
                exp_preds = np.exp(preds[0] - np.max(preds[0]))
                probs = exp_preds / np.sum(exp_preds)
                confidence = float(probs[idx])

                # Imprimir top 5 para diagnóstico en la consola
                sorted_indices = np.argsort(preds[0])[::-1]
                top_5 = [(classes[int(i)], round(float(probs[int(i)]), 4)) for i in sorted_indices[:5]]
                print(f"[MobileNetV2] detectadas top 5: {top_5}", flush=True)

                label_lower = label.lower().replace("_", " ")
                material = None

                # Mapear clase de ImageNet a residuo de EcoVision (solo PET, Papel, Lata)
                if any(w in label_lower for w in ["water bottle", "pop bottle", "pill bottle", "plastic bag", "bag", "packet", "tub", "container", "balloon"]):
                    material = "PET"
                elif any(w in label_lower for w in ["envelope", "book", "notebook", "journal", "paper", "binder", "menu", "page", "tissue", "toilet tissue"]):
                    material = "Papel"
                elif any(w in label_lower for w in ["can", "tin can", "pot", "kettle", "bucket", "beaker", "measuring cup"]):
                    material = "Lata"

                if material:
                    return {"success": True, "material": material,
                            "confidence": round(confidence, 3),
                            "mode": "mobilenetv2", "raw_label": label}
        except Exception as e:
            print(f"[MobileNetV2] error de inferencia: {e}", flush=True)

    # 3. Fallback al mock estable original si falla el modelo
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
