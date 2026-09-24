"""Object detection + tracking with a stock COCO YOLO model."""

from __future__ import annotations

from collections.abc import Iterator

import cv2

from .core import COCO_CLASSES, Detection, FrameResult


class VideoDetector:
    def __init__(self, model: str = "yolo11n.pt", imgsz: int = 960, conf: float = 0.3):
        from ultralytics import YOLO

        self.model = YOLO(model)
        self.imgsz = imgsz
        self.conf = conf

    def run(self, video_path: str, sample_fps: float = 5.0) -> Iterator[FrameResult]:
        """Yield detections for every Nth frame, tracked across the video."""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise FileNotFoundError(f"cannot open video: {video_path}")
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        step = max(1, round(fps / sample_fps))
        index = 0
        try:
            while True:
                ok, image = cap.read()
                if not ok:
                    break
                if index % step == 0:
                    yield FrameResult(index, index / fps, image, self._detect(image))
                index += 1
        finally:
            cap.release()

    def _detect(self, image) -> list[Detection]:
        result = self.model.track(
            image,
            persist=True,
            tracker="bytetrack.yaml",
            classes=list(COCO_CLASSES),
            imgsz=self.imgsz,
            conf=self.conf,
            verbose=False,
        )[0]
        boxes = result.boxes
        if boxes is None or len(boxes) == 0:
            return []
        ids = boxes.id.int().tolist() if boxes.id is not None else [None] * len(boxes)
        return [
            Detection(track_id, COCO_CLASSES[int(cls)], float(conf), tuple(xyxy))
            for track_id, cls, conf, xyxy in zip(
                ids, boxes.cls.tolist(), boxes.conf.tolist(), boxes.xyxy.tolist(), strict=True
            )
        ]
