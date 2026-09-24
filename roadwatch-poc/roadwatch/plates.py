"""Find the licence plate inside a vehicle box.

Two back-ends:
- a YOLO plate model (``--plate-model``), e.g. one trained on Thai plates in
  Roboflow and exported as ``.pt``; this is what production should use.
- a colour/shape heuristic that needs no weights, good enough for the POC:
  Thai plates are bright (white, or yellow for public vehicles), roughly
  rectangular, and full of dark character strokes.
"""

from __future__ import annotations

import cv2
import numpy as np

from .core import Box, clip_box

# Width/height ratios: car plates are ~34x15 cm, motorcycle plates ~17x12 cm.
MIN_ASPECT, MAX_ASPECT = 1.1, 3.4


class PlateFinder:
    def __init__(self, model_path: str | None = None, conf: float = 0.25):
        self.model = None
        self.conf = conf
        if model_path:
            from ultralytics import YOLO

            self.model = YOLO(model_path)

    def find(self, image: np.ndarray, vehicle_box: Box) -> tuple[Box, float] | None:
        """Return (plate box in full-frame pixels, score) or None."""
        h, w = image.shape[:2]
        x1, y1, x2, y2 = clip_box(vehicle_box, w, h)
        if x2 - x1 < 16 or y2 - y1 < 16:
            return None
        crop = image[y1:y2, x1:x2]
        found = self._find_yolo(crop) if self.model is not None else find_plate_heuristic(crop)
        if found is None:
            return None
        (px1, py1, px2, py2), score = found
        return (px1 + x1, py1 + y1, px2 + x1, py2 + y1), score

    def _find_yolo(self, crop: np.ndarray) -> tuple[Box, float] | None:
        result = self.model.predict(crop, conf=self.conf, verbose=False)[0]
        if result.boxes is None or len(result.boxes) == 0:
            return None
        best = int(result.boxes.conf.argmax())
        return tuple(result.boxes.xyxy[best].tolist()), float(result.boxes.conf[best])


def find_plate_heuristic(crop: np.ndarray) -> tuple[Box, float] | None:
    """Look for a bright rectangle with dark strokes in the lower part of a vehicle."""
    ch, cw = crop.shape[:2]
    top = int(ch * 0.35)  # plates sit in the lower part of the vehicle
    region = crop[top:]
    hsv = cv2.cvtColor(region, cv2.COLOR_BGR2HSV)
    hue, sat, val = cv2.split(hsv)
    white = (val > 140) & (sat < 70)
    yellow = (hue > 15) & (hue < 38) & (sat > 90) & (val > 130)
    mask = ((white | yellow) * 255).astype(np.uint8)
    # Close the gaps the characters punch into the plate background.
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (max(3, cw // 40), max(3, ch // 60)))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
    crop_area = ch * cw
    best: tuple[Box, float] | None = None
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = w * h
        if not (0.004 * crop_area <= area <= 0.2 * crop_area) or h < 6:
            continue
        aspect = w / h
        if not MIN_ASPECT <= aspect <= MAX_ASPECT:
            continue
        rectangularity = cv2.contourArea(contour) / area
        if rectangularity < 0.6:
            continue
        # Characters: a plate interior has dark strokes, a blank light panel does not.
        inner = gray[y + h // 6 : y + h - h // 6, x + w // 12 : x + w - w // 12]
        if inner.size == 0:
            continue
        dark_ratio = float((inner < inner.mean() - 40).mean())
        if not 0.06 <= dark_ratio <= 0.55:
            continue
        score = rectangularity * min(1.0, dark_ratio / 0.15)
        if best is None or score > best[1]:
            best = ((x, y + top, x + w, y + h + top), score)
    return best
