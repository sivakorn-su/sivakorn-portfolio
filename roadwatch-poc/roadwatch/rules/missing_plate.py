"""Vehicles seen clearly for a while but never showing a plate."""

from __future__ import annotations

from dataclasses import dataclass

from ..core import VEHICLE_CLASSES, Case, Detection, FrameResult
from .base import Rule


@dataclass
class _Track:
    cls_name: str
    good_views: int = 0
    plate_hits: int = 0
    t_start: float = 0.0
    t_end: float = 0.0
    best_area: float = 0.0
    best_frame: int = 0
    best_box: tuple = ()


class MissingPlateRule(Rule):
    name = "missing_plate"

    def __init__(
        self,
        plates,
        min_area_frac: float = 0.012,
        min_width_px: int = 160,
        min_good_views: int = 6,
        max_hit_ratio: float = 0.1,
        edge_margin: int = 4,
    ):
        super().__init__(plates)
        self.min_area_frac = min_area_frac
        self.min_width_px = min_width_px
        self.min_good_views = min_good_views
        self.max_hit_ratio = max_hit_ratio
        self.edge_margin = edge_margin
        self.tracks: dict[int, _Track] = {}

    def _is_good_view(self, det: Detection, width: int, height: int) -> bool:
        """Big enough that a plate would be readable, and not cut off by the frame edge."""
        x1, y1, x2, y2 = det.box
        m = self.edge_margin
        inside = x1 > m and y1 > m and x2 < width - m and y2 < height - m
        big = det.area >= self.min_area_frac * width * height and det.width >= self.min_width_px
        return inside and big

    def update(self, frame: FrameResult) -> None:
        height, width = frame.image.shape[:2]
        for det in frame.detections:
            if det.track_id is None or det.cls_name not in VEHICLE_CLASSES:
                continue
            if not self._is_good_view(det, width, height):
                continue
            track = self.tracks.get(det.track_id)
            if track is None:
                track = self.tracks[det.track_id] = _Track(det.cls_name, t_start=frame.t_sec)
            track.good_views += 1
            track.t_end = frame.t_sec
            if self.plates.find(frame.image, det.box) is not None:
                track.plate_hits += 1
            if det.area > track.best_area:
                track.best_area = det.area
                track.best_frame = frame.index
                track.best_box = det.box

    def finalize(self) -> list[Case]:
        cases = []
        for track_id, track in self.tracks.items():
            if track.good_views < self.min_good_views:
                continue
            hit_ratio = track.plate_hits / track.good_views
            if hit_ratio > self.max_hit_ratio:
                continue
            cases.append(
                Case(
                    rule=self.name,
                    track_id=track_id,
                    cls_name=track.cls_name,
                    t_start=track.t_start,
                    t_end=track.t_end,
                    best_frame=track.best_frame,
                    box=track.best_box,
                    score=round(1.0 - hit_ratio, 3),
                    extra={"good_views": track.good_views, "plate_hits": track.plate_hits},
                )
            )
        return cases
