"""Scan a dashcam video and write candidate cases for review."""

from __future__ import annotations

import time
from datetime import datetime
from pathlib import Path

from .detector import VideoDetector
from .evidence import read_frames, write_case
from .gps import Track, start_time_from_filename
from .plates import PlateFinder
from .rules import RULES


def scan(
    video_path: str,
    out_dir: str | Path,
    rules: list[str] | None = None,
    model: str = "yolo11n.pt",
    plate_model: str | None = None,
    sample_fps: float = 5.0,
    start_time: datetime | None = None,
    track: Track | None = None,
    log=print,
) -> list[dict]:
    out_dir = Path(out_dir)
    plates = PlateFinder(plate_model)
    active = [RULES[name](plates) for name in (rules or list(RULES))]
    detector = VideoDetector(model)
    start_time = start_time or start_time_from_filename(video_path)

    began = time.time()
    frames = 0
    for frame in detector.run(video_path, sample_fps=sample_fps):
        for rule in active:
            rule.update(frame)
        frames += 1
        if frames % 100 == 0:
            log(f"  {frame.t_sec:7.1f}s of video, {frames} frames analysed")

    cases = [case for rule in active for case in rule.finalize()]
    snapshots = read_frames(video_path, {case.best_frame for case in cases})
    stem = Path(video_path).stem
    records = []
    for case in sorted(cases, key=lambda c: c.t_start):
        case.snapshot = snapshots.get(case.best_frame)
        if case.snapshot is None:
            continue
        case_id = f"{stem}_{case.rule}_{case.track_id}_{int(case.t_start)}"
        records.append(write_case(case, case_id, out_dir, video_path, plates, start_time, track))
    log(f"done: {frames} frames in {time.time() - began:.0f}s, {len(records)} candidate cases -> {out_dir}")
    return records
