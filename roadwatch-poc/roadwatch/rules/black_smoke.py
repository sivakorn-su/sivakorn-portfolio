"""Dark exhaust plumes behind buses and trucks.

Heuristic, no training data needed: compare the area just below and around
the rear of a heavy vehicle with a patch of road further down the frame.
Black smoke is darker than that road, colourless, and blurs away texture.
It must persist for several sampled frames to count.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from ..core import HEAVY_CLASSES, Box, Case, FrameResult, clip_box
from .base import Rule


def smoke_score(image: np.ndarray, box: Box) -> float:
    """0..1: how much the region behind a vehicle looks like dark smoke."""
    h, w = image.shape[:2]
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    roi = clip_box((x1 - 0.15 * bw, y1 + 0.55 * bh, x2 + 0.15 * bw, y2 + 0.35 * bh), w, h)
    ref = clip_box((x1, y2 + 0.4 * bh, x2, y2 + 0.8 * bh), w, h)
    if roi[3] - roi[1] < 8 or ref[3] - ref[1] < 8:
        return 0.0

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    roi_hsv = hsv[roi[1] : roi[3], roi[0] : roi[2]]
    ref_v = float(np.median(hsv[ref[1] : ref[3], ref[0] : ref[2], 2]))

    sat, val = roi_hsv[..., 1], roi_hsv[..., 2]
    dark = (val < ref_v - 35) & (sat < 60)
    # Exclude the vehicle body itself: tyres and bumpers are dark too.
    body = np.zeros(dark.shape, bool)
    bx1, by1, bx2, by2 = clip_box(box, w, h)
    body[max(0, by1 - roi[1]) : max(0, by2 - roi[1]), max(0, bx1 - roi[0]) : max(0, bx2 - roi[0])] = True
    outside = ~body
    if outside.sum() < 50:
        return 0.0
    dark_frac = float(dark[outside].mean())

    # Smoke is soft: lower edge energy than the road reference.
    roi_lap = cv2.Laplacian(gray[roi[1] : roi[3], roi[0] : roi[2]], cv2.CV_64F)
    ref_lap = cv2.Laplacian(gray[ref[1] : ref[3], ref[0] : ref[2]], cv2.CV_64F)
    ref_energy = float(np.abs(ref_lap).mean()) + 1e-6
    softness = 1.0 - min(1.0, float(np.abs(roi_lap[outside]).mean()) / ref_energy)

    return float(np.clip(dark_frac * 2.0, 0, 1) * (0.5 + 0.5 * softness))


@dataclass
class _Track:
    cls_name: str
    hits: int = 0
    t_start: float = 0.0
    t_end: float = 0.0
    best_score: float = 0.0
    best_frame: int = 0
    best_box: tuple = ()


class BlackSmokeRule(Rule):
    name = "black_smoke"

    def __init__(self, plates, threshold: float = 0.45, min_hits: int = 3):
        super().__init__(plates)
        self.threshold = threshold
        self.min_hits = min_hits
        self.tracks: dict[int, _Track] = {}

    def update(self, frame: FrameResult) -> None:
        for det in frame.detections:
            if det.track_id is None or det.cls_name not in HEAVY_CLASSES:
                continue
            score = smoke_score(frame.image, det.box)
            if score < self.threshold:
                continue
            track = self.tracks.setdefault(det.track_id, _Track(det.cls_name, t_start=frame.t_sec))
            track.hits += 1
            track.t_end = frame.t_sec
            if score > track.best_score:
                track.best_score = score
                track.best_frame = frame.index
                track.best_box = det.box

    def finalize(self) -> list[Case]:
        return [
            Case(
                rule=self.name,
                track_id=track_id,
                cls_name=track.cls_name,
                t_start=track.t_start,
                t_end=track.t_end,
                best_frame=track.best_frame,
                box=track.best_box,
                score=round(track.best_score, 3),
                extra={"smoke_frames": track.hits},
            )
            for track_id, track in self.tracks.items()
            if track.hits >= self.min_hits
        ]
