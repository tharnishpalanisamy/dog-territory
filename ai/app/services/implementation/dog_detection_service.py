from io import BytesIO
from threading import Lock

from PIL import Image
from ultralytics import YOLO


class DogDetectionService:
    DOG_CLASS_ID = 16

    def __init__(self, model_path: str = "yolov8n.pt"):
        self.model = YOLO(model_path)
        self._lock = Lock()

    def detect(self, image_bytes: bytes) -> list[dict]:
        image = Image.open(BytesIO(image_bytes)).convert("RGB")

        with self._lock:
            results = self.model.predict(
                source=image, classes=[self.DOG_CLASS_ID], verbose=False
            )
        detections = []

        for result in results:
            if result.boxes is None:
                continue

            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()

                detections.append(
                    {
                        "confidence": float(box.conf[0]),
                        "bounding_box": {
                            "x1": float(x1),
                            "y1": float(y1),
                            "x2": float(x2),
                            "y2": float(y2),
                        },
                    }
                )
        return detections
