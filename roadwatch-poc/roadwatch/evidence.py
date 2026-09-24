"""Write each case to disk: annotated snapshot, plate crop, short clip, case.json."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import cv2

from .core import Case, clip_box
from .gps import Track, format_th
from .plates import PlateFinder
from .violations import VEHICLE_TH, VIOLATIONS

RED, GREEN = (0, 0, 255), (0, 200, 0)
REVIEW_FIELDS = (
    "status", "plate_text", "plate_province", "place_note", "notes",
    "submitted_at", "outcome", "amount_received",
)  # fmt: skip


def read_frames(video_path: str, indices: set[int]) -> dict[int, cv2.Mat]:
    """Fetch specific frames by seeking; cheaper than keeping frames in memory."""
    cap = cv2.VideoCapture(video_path)
    frames = {}
    for index in sorted(indices):
        cap.set(cv2.CAP_PROP_POS_FRAMES, index)
        ok, image = cap.read()
        if ok:
            frames[index] = image
    cap.release()
    return frames


def cut_clip(video_path: str, out_path: Path, start: float, end: float) -> bool:
    """Re-encode a short H.264 clip that plays in any browser."""
    import imageio_ffmpeg

    cmd = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
        "-ss", f"{max(0.0, start):.2f}", "-i", video_path, "-t", f"{end - max(0.0, start):.2f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
        "-an", "-movflags", "+faststart", str(out_path),
    ]  # fmt: skip
    return subprocess.run(cmd, check=False).returncode == 0 and out_path.exists()


def write_case(
    case: Case,
    case_id: str,
    out_dir: Path,
    video_path: str,
    plates: PlateFinder,
    start_time: datetime | None,
    track: Track | None,
    pad_s: float = 3.0,
) -> dict:
    case_dir = out_dir / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    image = case.snapshot
    h, w = image.shape[:2]

    plate = plates.find(image, case.box)
    annotated = image.copy()
    x1, y1, x2, y2 = clip_box(case.box, w, h)
    cv2.rectangle(annotated, (x1, y1), (x2, y2), RED, 3)
    cv2.putText(annotated, case.rule, (x1, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, RED, 2)
    if plate:
        px1, py1, px2, py2 = clip_box(plate[0], w, h)
        cv2.rectangle(annotated, (px1, py1), (px2, py2), GREEN, 2)
        crop = image[py1:py2, px1:px2]
        cv2.imwrite(
            str(case_dir / "plate.jpg"), cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        )
    cv2.imwrite(str(case_dir / "snapshot.jpg"), annotated, [cv2.IMWRITE_JPEG_QUALITY, 90])
    # Unannotated vehicle crop: agencies may prefer an untouched image.
    cv2.imwrite(str(case_dir / "vehicle.jpg"), image[y1:y2, x1:x2])

    has_clip = cut_clip(video_path, case_dir / "clip.mp4", case.t_start - pad_s, case.t_end + pad_s)

    info = VIOLATIONS[case.rule]
    record = {
        "id": case_id,
        "rule": case.rule,
        "violation_th": info["name_th"],
        "fine_th": info["fine_th"],
        "agency_th": info["agency_th"],
        "channel_url": info["channel_url"],
        "cls_name": case.cls_name,
        "vehicle_type_th": VEHICLE_TH.get(case.cls_name, case.cls_name),
        "track_id": case.track_id,
        "score": case.score,
        "video": str(Path(video_path).resolve()),
        "video_t_start": round(case.t_start, 2),
        "video_t_end": round(case.t_end, 2),
        "frame": case.best_frame,
        "box": [round(v, 1) for v in case.box],
        "plate_box": [round(v, 1) for v in plate[0]] if plate else None,
        "files": {
            "snapshot": "snapshot.jpg",
            "vehicle": "vehicle.jpg",
            "plate": "plate.jpg" if plate else None,
            "clip": "clip.mp4" if has_clip else None,
        },
        "extra": case.extra,
        "wall_time": None,
        "wall_time_th": None,
        "lat": None,
        "lon": None,
        # Filled in by the reviewer.
        "status": "pending",  # pending | approved | rejected
        "plate_text": "",
        "plate_province": "",
        "place_note": "",
        "notes": "",
        # Filled in after reporting, to measure what actually pays.
        "submitted_at": "",
        "outcome": "",  # "" | waiting | paid | no_action
        "amount_received": None,
    }
    if start_time is not None:
        when = start_time + timedelta(seconds=case.t_start)
        record["wall_time"] = when.isoformat()
        record["wall_time_th"] = format_th(when)
        if track is not None:
            position = track.at(when)
            if position:
                record["lat"], record["lon"] = position
    case_file = case_dir / "case.json"
    if case_file.exists():
        # Re-scanning the same video must not wipe what the reviewer already entered.
        previous = json.loads(case_file.read_text())
        record.update({key: previous[key] for key in REVIEW_FIELDS if key in previous})
    case_file.write_text(json.dumps(record, ensure_ascii=False, indent=2))
    return record
