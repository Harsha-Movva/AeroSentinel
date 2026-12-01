
from pathlib import Path

from ultralytics import YOLO


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_ROOT / "artifacts"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_NAME = "yolo11n.pt"


class ObjectDetector:
    def __init__(self, confidence: float = 0.35):
        self.confidence = confidence
        self.model = YOLO(MODEL_NAME)

    def detect(self, image_path: str) -> list[dict]:
        """Run ordinary object detection on a single image."""

        image_path = Path(image_path)

        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        results = self.model.predict(
            source=str(image_path),
            conf=self.confidence,
            verbose=False
        )

        detections = []

        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                label = self.model.names[class_id]
                confidence = float(box.conf[0])

                x1, y1, x2, y2 = map(
                    float, box.xyxy[0].tolist()
                )

                detections.append({
                    "label": label,
                    "confidence": round(confidence, 4),
                    "track_id": None,
                    "bbox": [
                        round(x1, 2),
                        round(y1, 2),
                        round(x2, 2),
                        round(y2, 2)
                    ]
                })

        return detections

    def track(self, image_path: str) -> list[dict]:
        """Detect objects and assign tracking IDs across sequential frames."""

        image_path = Path(image_path)

        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        results = self.model.track(
            source=str(image_path),
            conf=self.confidence,
            persist=True,
            tracker="bytetrack.yaml",
            verbose=False
        )

        detections = []

        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                label = self.model.names[class_id]
                confidence = float(box.conf[0])

                track_id = None
                if box.id is not None:
                    track_id = int(box.id[0])

                x1, y1, x2, y2 = map(
                    float, box.xyxy[0].tolist()
                )

                detections.append({
                    "label": label,
                    "confidence": round(confidence, 4),
                    "track_id": track_id,
                    "bbox": [
                        round(x1, 2),
                        round(y1, 2),
                        round(x2, 2),
                        round(y2, 2)
                    ]
                })

        return detections
