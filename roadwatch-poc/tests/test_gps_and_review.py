import json
from datetime import datetime, timezone

import pytest

from roadwatch.gps import BANGKOK, format_th, load_track, start_time_from_filename
from roadwatch.review import create_app
from roadwatch.violations import report_text

GPX = """<?xml version="1.0"?>
<gpx xmlns="http://www.topografix.com/GPX/1/1"><trk><trkseg>
<trkpt lat="13.7000" lon="100.5000"><time>2026-09-24T01:15:00Z</time></trkpt>
<trkpt lat="13.7010" lon="100.5020"><time>2026-09-24T01:15:10Z</time></trkpt>
</trkseg></trk></gpx>"""

NMEA = "$GPRMC,011500.00,A,1342.0000,N,10030.0000,E,10.0,0.0,240926,,,A*00\n"


def test_gpx_interpolation(tmp_path):
    path = tmp_path / "ride.gpx"
    path.write_text(GPX)
    track = load_track(path)
    lat, lon = track.at(datetime(2026, 9, 24, 8, 15, 5, tzinfo=BANGKOK))
    assert lat == pytest.approx(13.7005) and lon == pytest.approx(100.501)
    assert track.at(datetime(2026, 9, 24, 9, 0, tzinfo=BANGKOK)) is None


def test_nmea_rmc(tmp_path):
    path = tmp_path / "ride.nmea"
    path.write_text(NMEA)
    track = load_track(path)
    assert track.points == [(datetime(2026, 9, 24, 1, 15, tzinfo=timezone.utc), 13.7, 100.5)]


def test_start_time_from_dashcam_filenames():
    expected = datetime(2026, 9, 24, 8, 15, 0, tzinfo=BANGKOK)
    assert start_time_from_filename("2026_0924_081500_F.MP4") == expected
    assert start_time_from_filename("REC20260924081500.mp4") == expected
    assert start_time_from_filename("clip.mp4") is None
    assert format_th(expected) == "24/9/2569 เวลา 08:15:00 น."


def make_case(root, case_id="v_missing_plate_1_3", **overrides):
    record = {
        "id": case_id, "rule": "missing_plate", "violation_th": "ไม่ติดแผ่นป้ายทะเบียน",
        "fine_th": "ปรับไม่เกิน 2,000 บาท", "agency_th": "กรมการขนส่งทางบก", "channel_url": None,
        "cls_name": "car", "vehicle_type_th": "รถยนต์", "score": 1.0, "video": "/v.mp4",
        "video_t_start": 3.0, "video_t_end": 5.0, "files": {"clip": None, "plate": None},
        "extra": {}, "wall_time": "2026-09-24T08:15:03+07:00", "wall_time_th": "24/9/2569 เวลา 08:15:03 น.",
        "lat": 13.7, "lon": 100.5, "status": "pending", "plate_text": "", "plate_province": "",
        "place_note": "", "notes": "", "submitted_at": "", "outcome": "", "amount_received": None,
    }  # fmt: skip
    record.update(overrides)
    (root / case_id).mkdir(parents=True)
    (root / case_id / "case.json").write_text(json.dumps(record, ensure_ascii=False))
    return record


def test_report_text_contains_plate_time_and_map_link(tmp_path):
    text = report_text(make_case(tmp_path, plate_text="1กข 1234", plate_province="กรุงเทพมหานคร"))
    assert "ทะเบียน: 1กข 1234 กรุงเทพมหานคร" in text
    assert "24/9/2569 เวลา 08:15:03 น." in text
    assert "https://maps.google.com/?q=13.700000,100.500000" in text


def test_review_flow_updates_case_and_exports_csv(tmp_path):
    make_case(tmp_path)
    client = create_app(tmp_path).test_client()

    assert "ไม่ติดแผ่นป้ายทะเบียน" in client.get("/").get_data(as_text=True)
    response = client.post(
        "/case/v_missing_plate_1_3",
        data={"status": "approved", "plate_text": "1กข 1234", "outcome": "paid", "amount_received": "1000"},
    )
    assert response.status_code == 302
    saved = json.loads((tmp_path / "v_missing_plate_1_3" / "case.json").read_text())
    assert saved["status"] == "approved" and saved["plate_text"] == "1กข 1234"
    assert saved["amount_received"] == 1000.0
    assert "1,000" in client.get("/").get_data(as_text=True)

    csv_text = client.get("/export.csv").get_data(as_text=True)
    assert csv_text.startswith("﻿id,rule")
    assert "1กข 1234" in csv_text


def test_review_rejects_path_traversal(tmp_path):
    make_case(tmp_path)
    client = create_app(tmp_path).test_client()
    assert client.get("/case/..").status_code == 404
    assert client.get("/media/../etc/passwd").status_code == 404
