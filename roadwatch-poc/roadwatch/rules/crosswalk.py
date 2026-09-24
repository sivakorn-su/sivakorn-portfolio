"""Vehicles driving over a zebra crossing while a pedestrian is on it.

Zebra detection is a heuristic: in the lower half of the frame, a crossing
shows up as rows with many evenly spaced bright stripes. A case is raised
when, in the same frame, a pedestrian's feet and another vehicle's wheels
are both inside that band and close to each other.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from ..core import VEHICLE_CLASSES, Case, FrameResult
from .base import Rule


def find_zebra_band(image: np.ndarray, min_stripes: int = 4) -> tuple[int, int] | None:
    """Return (y_top, y_bottom) of a zebra crossing in the frame, or None."""
    h, w = image.shape[:2]
    y0 = h // 2
    hsv = cv2.cvtColor(image[y0:], cv2.COLOR_BGR2HSV)
    bright = ((hsv[..., 2] > 170) & (hsv[..., 1] < 50)).astype(np.int8)

    min_width = max(3, w // 80)
    zebra_rows = np.zeros(bright.shape[0], bool)
    for r in range(bright.shape[0]):
        row = bright[r]
        edges = np.flatnonzero(np.diff(np.concatenate(([0], row, [0]))))
        starts, ends = edges[::2], edges[1::2]
        widths = ends - starts
        stripes = widths[widths >= min_width]
        if len(stripes) < min_stripes:
            continue
        # Stripes of a crossing are similar in width.
        if stripes.std() / stripes.mean() < 0.6:
            zebra_rows[r] = True

    # Smooth and keep the tallest run of zebra rows.
    smoothed = np.convolve(zebra_rows.astype(float), np.ones(5) / 5, mode="same") > 0.5
    best, start = None, None
    for r, on in enumerate(np.append(smoothed, False)):
        if on and start is None:
            start = r
        elif not on and start is not None:
            if best is None or r - start > best[1] - best[0]:
                best = (start, r)
            start = None
    if best is None or best[1] - best[0] < max(6, h // 60):
        return None
    return best[0] + y0, best[1] + y0


@dataclass
class _Event:
    cls_name: str
    t_start: float
    t_end: float
    frame: int
    box: tuple
    hits: int = 1


class CrosswalkRule(Rule):
    name = "crosswalk_no_yield"

    def __init__(self, plates, margin_frac: float = 0.03, max_gap_frac: float = 0.35, min_hits: int = 2):
        super().__init__(plates)
        self.margin_frac = margin_frac
        self.max_gap_frac = max_gap_frac
        self.min_hits = min_hits
        self.events: dict[int, _Event] = {}

    def update(self, frame: FrameResult) -> None:
        people = [d for d in frame.detections if d.cls_name == "person"]
        vehicles = [d for d in frame.detections if d.cls_name in VEHICLE_CLASSES and d.track_id is not None]
        if not people or not vehicles:
            return
        band = find_zebra_band(frame.image)
        if band is None:
            return
        h, w = frame.image.shape[:2]
        margin = self.margin_frac * h
        top, bottom = band[0] - margin, band[1] + margin

        walkers = [p for p in people if top <= p.foot[1] <= bottom]
        for vehicle in vehicles:
            if not top <= vehicle.foot[1] <= bottom:
                continue
            near = any(abs(p.foot[0] - vehicle.foot[0]) < self.max_gap_frac * w for p in walkers)
            if not near:
                continue
            event = self.events.get(vehicle.track_id)
            if event is None:
                self.events[vehicle.track_id] = _Event(
                    vehicle.cls_name, frame.t_sec, frame.t_sec, frame.index, vehicle.box
                )
            else:
                event.hits += 1
                event.t_end = frame.t_sec

    def finalize(self) -> list[Case]:
        return [
            Case(
                rule=self.name,
                track_id=track_id,
                cls_name=event.cls_name,
                t_start=event.t_start,
                t_end=event.t_end,
                best_frame=event.frame,
                box=event.box,
                score=min(1.0, event.hits / 5),
                extra={"frames_on_crossing": event.hits},
            )
            for track_id, event in self.events.items()
            if event.hits >= self.min_hits
        ]
