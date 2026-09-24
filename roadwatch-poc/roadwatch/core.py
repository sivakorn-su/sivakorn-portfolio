"""Shared data types for the RoadWatch pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

# COCO class ids produced by the stock YOLO model.
COCO_CLASSES = {0: "person", 1: "bicycle", 2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}
VEHICLE_CLASSES = {"car", "motorcycle", "bus", "truck"}
HEAVY_CLASSES = {"bus", "truck"}

Box = tuple[float, float, float, float]  # x1, y1, x2, y2 in pixels


@dataclass
class Detection:
    track_id: int | None
    cls_name: str
    conf: float
    box: Box

    @property
    def width(self) -> float:
        return self.box[2] - self.box[0]

    @property
    def height(self) -> float:
        return self.box[3] - self.box[1]

    @property
    def area(self) -> float:
        return max(0.0, self.width) * max(0.0, self.height)

    @property
    def foot(self) -> tuple[float, float]:
        """Bottom-centre point: where the object touches the road."""
        return ((self.box[0] + self.box[2]) / 2, self.box[3])


@dataclass
class FrameResult:
    index: int  # frame number in the source video
    t_sec: float  # seconds from the start of the video
    image: np.ndarray  # BGR frame
    detections: list[Detection]


@dataclass
class Case:
    """A candidate violation found by a rule, waiting for human review."""

    rule: str
    track_id: int | None
    cls_name: str
    t_start: float
    t_end: float
    best_frame: int
    box: Box
    score: float
    plate_box: Box | None = None
    extra: dict[str, Any] = field(default_factory=dict)
    # Frame used for the snapshot; filled in by the pipeline, not by rules.
    snapshot: np.ndarray | None = field(default=None, repr=False)


def clip_box(box: Box, width: int, height: int) -> tuple[int, int, int, int]:
    x1, y1, x2, y2 = box
    return (
        int(max(0, min(width - 1, x1))),
        int(max(0, min(height - 1, y1))),
        int(max(0, min(width, x2))),
        int(max(0, min(height, y2))),
    )
