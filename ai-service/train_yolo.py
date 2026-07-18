"""Fine-tuning de YOLOv11 con el dataset TACO para EcoVision.
Ejecutar idealmente en Google Colab con GPU (Runtime > T4):

    !pip install ultralytics roboflow
    !python train_yolo.py

Al terminar, copiar runs/detect/train/weights/best.pt
a ai-service/models/ecovision_yolo.pt y levantar con AI_MODE=real.
"""
from ultralytics import YOLO

# Opción A (recomendada): TACO ya anotado en formato YOLO vía Roboflow Universe.
# Busca "TACO trash dataset" en universe.roboflow.com, exporta en formato YOLOv11
# y descarga; obtendrás un data.yaml. Ajusta la ruta:
DATA_YAML = "datasets/taco/data.yaml"

# Mapea las clases del dataset a las 6 de EcoVision editando data.yaml:
# names: [PET, Papel, Cartón, Vidrio, Lata, Electrónicos]

model = YOLO("yolo11n.pt")  # nano: entrena rápido, suficiente para MVP
model.train(
    data=DATA_YAML,
    epochs=50,
    imgsz=640,
    batch=16,
    patience=10,       # early stopping
    project="runs/detect",
)
metrics = model.val()
print(f"mAP50: {metrics.box.map50:.3f}")
model.export(format="onnx")  # opcional: inferencia más rápida en CPU
