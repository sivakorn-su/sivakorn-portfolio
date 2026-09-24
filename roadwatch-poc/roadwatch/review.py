"""Local review page: approve or reject each candidate, then copy the report text.

It also tracks what happened after reporting (waiting / paid / no action and
the amount received), which is the number the POC exists to measure.
"""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path

from flask import (
    Flask,
    Response,
    abort,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)

from .violations import report_text

EDITABLE = ["status", "plate_text", "plate_province", "place_note", "notes", "submitted_at", "outcome"]
STATUS_TH = {"pending": "รอตรวจ", "approved": "อนุมัติ", "rejected": "ไม่ใช่"}
OUTCOME_TH = {"": "-", "waiting": "รอผล", "paid": "ได้เงินแล้ว", "no_action": "ไม่ดำเนินการ"}


def create_app(cases_dir: str | Path) -> Flask:
    root = Path(cases_dir).resolve()
    app = Flask(__name__)

    def load_all() -> list[dict]:
        if not root.exists():
            return []
        cases = [json.loads(p.read_text()) for p in sorted(root.glob("*/case.json"))]
        return sorted(cases, key=lambda c: (c["wall_time"] or "", c["video"], c["video_t_start"]))

    def case_path(case_id: str) -> Path:
        path = (root / case_id / "case.json").resolve()
        if path.parent.parent != root or not path.exists():
            abort(404)
        return path

    @app.get("/")
    def index():
        cases = load_all()
        counts = {key: sum(c["status"] == key for c in cases) for key in STATUS_TH}
        paid = [c for c in cases if c["outcome"] == "paid"]
        wanted = request.args.get("status")
        shown = [c for c in cases if not wanted or c["status"] == wanted]
        return render_template(
            "index.html",
            cases=shown,
            total=len(cases),
            counts=counts,
            paid_count=len(paid),
            paid_total=sum(c["amount_received"] or 0 for c in paid),
            status_th=STATUS_TH,
            outcome_th=OUTCOME_TH,
        )

    @app.route("/case/<case_id>", methods=["GET", "POST"])
    def detail(case_id: str):
        path = case_path(case_id)
        case = json.loads(path.read_text())
        if request.method == "POST":
            for key in EDITABLE:
                if key in request.form:
                    case[key] = request.form[key].strip()
            if case["status"] not in STATUS_TH:
                case["status"] = "pending"
            if case["outcome"] not in OUTCOME_TH:
                case["outcome"] = ""
            amount = request.form.get("amount_received", "").strip()
            try:
                case["amount_received"] = float(amount) if amount else None
            except ValueError:
                pass
            path.write_text(json.dumps(case, ensure_ascii=False, indent=2))
            return redirect(url_for("detail", case_id=case_id))
        return render_template(
            "case.html", c=case, report=report_text(case), status_th=STATUS_TH, outcome_th=OUTCOME_TH
        )

    @app.get("/media/<case_id>/<name>")
    def media(case_id: str, name: str):
        case_path(case_id)
        return send_from_directory(root / case_id, name)

    @app.get("/export.csv")
    def export():
        columns = [
            "id", "rule", "violation_th", "cls_name", "wall_time", "lat", "lon", "plate_text",
            "plate_province", "status", "submitted_at", "outcome", "amount_received", "score",
        ]  # fmt: skip
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(load_all())
        # BOM so Excel opens Thai text correctly.
        headers = {"Content-Disposition": "attachment; filename=roadwatch_cases.csv"}
        return Response("\ufeff" + buffer.getvalue(), mimetype="text/csv", headers=headers)

    return app
