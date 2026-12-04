"""python -m edge_engine <command>  (run from the repository root)

ingest     --date YYYY-MM-DD [--days N]   stage 1: sportsbooks + Liquid for that ET slate
benchmark                                stage 2: no-vig consensus from each event's latest fetch
report     --date YYYY-MM-DD [--days N]  write reports/slate_<date>.md
signals | gates | cards | grade          stages 3-6 (Weeks 2-3)

Read-only research: nothing here places, previews or confirms an order.
"""
from __future__ import annotations

import argparse
import json
from datetime import date, timedelta

from .store import Store
from .timeutil import utcnow


def main(argv=None):
    ap = argparse.ArgumentParser(prog="edge_engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("ingest")
    p.add_argument("--date", required=True, type=date.fromisoformat, help="ET slate date")
    p.add_argument("--days", type=int, default=1, help="slates to cover, starting at --date")
    p.add_argument("--no-sgo", action="store_true")
    p.add_argument("--no-liquid", action="store_true")
    sub.add_parser("benchmark")
    r = sub.add_parser("report")
    r.add_argument("--date", required=True, type=date.fromisoformat)
    r.add_argument("--days", type=int, default=1)
    r.add_argument("--week", action="store_true", help="weekly report (Week 3)")
    for name in ("signals", "gates", "cards", "grade"):
        s = sub.add_parser(name)
        s.add_argument("--at", default=None)
        s.add_argument("--date", default=None)
    args = ap.parse_args(argv)

    if args.cmd in ("signals", "gates", "cards", "grade") or getattr(args, "week", False):
        raise SystemExit(f"`{args.cmd}` is stage 3-6 work (handoff section 7, Weeks 2-3): not built yet")
    with Store() as store:
        if args.cmd == "ingest":
            from .ingest import run
            dates = [args.date + timedelta(days=i) for i in range(args.days)]
            out = run(store, dates, use_sgo=not args.no_sgo, use_liquid=not args.no_liquid)
            print(json.dumps(out, indent=1, default=str))
        elif args.cmd == "benchmark":
            from .benchmark import run
            print(json.dumps(run(store, utcnow()), indent=1))
        elif args.cmd == "report":
            from .report import write_slate_report
            print(write_slate_report(store, args.date, args.days))


if __name__ == "__main__":
    main()
