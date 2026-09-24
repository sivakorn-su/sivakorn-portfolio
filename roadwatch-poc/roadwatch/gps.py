"""Map a moment in the video to a wall-clock time and a GPS position.

Dashcams store GPS in vendor-specific ways. The POC reads the two formats
most camera apps and phone loggers can export: GPX and NMEA ($GPRMC).
"""

from __future__ import annotations

import bisect
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

BANGKOK = timezone(timedelta(hours=7))


class Track:
    def __init__(self, points: list[tuple[datetime, float, float]]):
        self.points = sorted(points)
        self.times = [p[0] for p in self.points]

    def at(self, when: datetime, max_gap_s: float = 30.0) -> tuple[float, float] | None:
        """Linearly interpolated (lat, lon), or None if no fix near that time."""
        if not self.points:
            return None
        i = bisect.bisect_left(self.times, when)
        if i < len(self.points) and self.times[i] == when:
            return self.points[i][1], self.points[i][2]
        if i == 0 or i == len(self.points):
            nearest = self.points[0] if i == 0 else self.points[-1]
            if abs((nearest[0] - when).total_seconds()) <= max_gap_s:
                return nearest[1], nearest[2]
            return None
        (t0, lat0, lon0), (t1, lat1, lon1) = self.points[i - 1], self.points[i]
        span = (t1 - t0).total_seconds()
        if span > max_gap_s:
            return None
        f = (when - t0).total_seconds() / span
        return lat0 + f * (lat1 - lat0), lon0 + f * (lon1 - lon0)


def load_track(path: str | Path) -> Track:
    text = Path(path).read_text(errors="ignore")
    if text.lstrip().startswith("<"):
        return Track(_parse_gpx(text))
    return Track(_parse_nmea(text))


def _parse_gpx(text: str) -> list[tuple[datetime, float, float]]:
    points = []
    for el in ET.fromstring(text).iter():
        if not el.tag.endswith("trkpt"):
            continue
        time_el = next((c for c in el if c.tag.endswith("time")), None)
        if time_el is None or not time_el.text:
            continue
        when = datetime.fromisoformat(time_el.text.strip().replace("Z", "+00:00"))
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        points.append((when, float(el.attrib["lat"]), float(el.attrib["lon"])))
    return points


def _nmea_coord(value: str, hemi: str) -> float:
    degrees_len = 2 if hemi in "NS" else 3
    deg = float(value[:degrees_len]) + float(value[degrees_len:]) / 60
    return -deg if hemi in "SW" else deg


def _parse_nmea(text: str) -> list[tuple[datetime, float, float]]:
    points = []
    for line in text.splitlines():
        fields = line.strip().split("*")[0].split(",")
        if not fields[0].endswith("RMC") or len(fields) < 10 or fields[2] != "A":
            continue
        hhmmss, ddmmyy = fields[1], fields[9]
        when = datetime.strptime(ddmmyy + hhmmss.split(".")[0], "%d%m%y%H%M%S").replace(tzinfo=timezone.utc)
        points.append((when, _nmea_coord(fields[3], fields[4]), _nmea_coord(fields[5], fields[6])))
    return points


_FILENAME_TIME = re.compile(r"(20\d{2})[_-]?(\d{2})[_-]?(\d{2})[_-]?(\d{2})[_-]?(\d{2})[_-]?(\d{2})")


def start_time_from_filename(path: str | Path) -> datetime | None:
    """Most dashcams name files like 2026_0924_081500 or 20260924081500 (local time)."""
    match = _FILENAME_TIME.search(Path(path).stem)
    if not match:
        return None
    try:
        return datetime(*map(int, match.groups()), tzinfo=BANGKOK)
    except ValueError:
        return None


def format_th(when: datetime) -> str:
    local = when.astimezone(BANGKOK)
    return f"{local.day}/{local.month}/{local.year + 543} เวลา {local:%H:%M:%S} น."
