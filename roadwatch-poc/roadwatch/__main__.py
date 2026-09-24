"""RoadWatch command line.

python -m roadwatch scan VIDEO [VIDEO ...] [--gps track.gpx] [--start 2026-09-24T08:15:00+07:00]
python -m roadwatch review [--port 8000]
"""

from __future__ import annotations

import argparse
from datetime import datetime

from .gps import BANGKOK, load_track
from .rules import RULES


def main() -> None:
    parser = argparse.ArgumentParser(prog="roadwatch")
    parser.add_argument("--out", default="out/cases", help="folder for cases (default: out/cases)")
    sub = parser.add_subparsers(dest="command", required=True)

    scan_p = sub.add_parser("scan", help="find candidate violations in dashcam videos")
    scan_p.add_argument("videos", nargs="+")
    scan_p.add_argument("--rules", default=",".join(RULES), help=f"comma list from: {', '.join(RULES)}")
    scan_p.add_argument("--model", default="yolo11n.pt", help="YOLO detection weights")
    scan_p.add_argument(
        "--plate-model", help="YOLO licence-plate weights (optional, better than the heuristic)"
    )
    scan_p.add_argument("--fps", type=float, default=5.0, help="frames per second to analyse")
    scan_p.add_argument("--gps", help="GPX or NMEA log covering the ride")
    scan_p.add_argument("--start", help="video start time, ISO format; default: parsed from file name")

    review_p = sub.add_parser("review", help="open the review page in a browser")
    review_p.add_argument("--host", default="127.0.0.1")
    review_p.add_argument("--port", type=int, default=8000)

    args = parser.parse_args()
    if args.command == "scan":
        from .pipeline import scan

        rules = args.rules.split(",")
        unknown = [name for name in rules if name not in RULES]
        if unknown:
            parser.error(f"unknown rule(s): {', '.join(unknown)}; choose from {', '.join(RULES)}")
        if args.start and len(args.videos) > 1:
            parser.error("--start applies to one video; scan videos one by one or rely on file names")
        track = load_track(args.gps) if args.gps else None
        start = None
        if args.start:
            start = datetime.fromisoformat(args.start)
            if start.tzinfo is None:
                start = start.replace(tzinfo=BANGKOK)
        for video in args.videos:
            print(f"scanning {video}")
            scan(
                video,
                args.out,
                rules=rules,
                model=args.model,
                plate_model=args.plate_model,
                sample_fps=args.fps,
                start_time=start,
                track=track,
            )
    else:
        from .review import create_app

        print(f"review page: http://{args.host}:{args.port}")
        create_app(args.out).run(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
