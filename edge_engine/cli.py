"""python -m edge_engine <command>  (run from the repository root)

ingest     --date YYYY-MM-DD [--days N]   stage 1: sportsbooks + Liquid for that ET slate
benchmark                                stage 2: no-vig consensus from each event's latest fetch
signals    [--date D]                    stage 3: log candidate signals (one type per row)
gates      [--date D]                    stages 3-4: log signals and every gate result
cards      --at T-2h|T-30m|now [--date D]  stages 3-5: signals, gates, and one card per market
checkpoint --date D --at T-2h|T-30m      ingest + benchmark + cards for that slate, in one go
report     --date YYYY-MM-DD [--days N]  write reports/slate_<date>.md
grade                                    stage 6 (Week 3)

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
    for name in ("signals", "gates", "cards"):
        s = sub.add_parser(name)
        s.add_argument("--at", default="now", help="checkpoint label: T-2h, T-30m or now")
        s.add_argument("--date", default=None, type=date.fromisoformat, help="only this ET slate")
    c = sub.add_parser("checkpoint")
    c.add_argument("--date", required=True, type=date.fromisoformat)
    c.add_argument("--at", required=True)
    c.add_argument("--no-sgo", action="store_true")
    sub.add_parser("grade")
    args = ap.parse_args(argv)

    if args.cmd == "grade" or getattr(args, "week", False):
        raise SystemExit(f"`{args.cmd}` is stage 6 work (handoff section 7, Week 3): not built yet")
    with Store() as store:
        if args.cmd == "ingest":
            from .ingest import run
            dates = [args.date + timedelta(days=i) for i in range(args.days)]
            out = run(store, dates, use_sgo=not args.no_sgo, use_liquid=not args.no_liquid)
            print(json.dumps(out, indent=1, default=str))
        elif args.cmd == "benchmark":
            from .benchmark import run
            print(json.dumps(run(store, utcnow()), indent=1))
        elif args.cmd in ("signals", "gates", "cards"):
            from .cards import run
            out = run(store, utcnow(), at=args.at, day=args.date,
                      persist_signals=True, persist_gates=args.cmd in ("gates", "cards"),
                      persist_cards=args.cmd == "cards")
            if args.cmd != "cards":
                out.pop("cards", None)
            else:
                for card in out["cards"]:
                    print(card.pop("render"), end="\n\n")
            print(json.dumps(out, indent=1, default=str))
        elif args.cmd == "checkpoint":
            from .benchmark import run as bench_run
            from .cards import run as cards_run
            from .ingest import run as ingest_run
            now = utcnow()
            ing = ingest_run(store, [args.date], now=now, use_sgo=not args.no_sgo)
            bench = bench_run(store, utcnow())
            out = cards_run(store, utcnow(), at=args.at, day=args.date)
            for card in out["cards"]:
                print(card.pop("render"), end="\n\n")
            print(json.dumps({"ingest": {k: ing.get(k) for k in ("sgo_objects", "sgo_month_used_before",
                                                                    "liquid_books", "liquid_errors",
                                                                    "mapping_errors")},
                              "benchmark": bench, "cards": out}, indent=1, default=str))
        elif args.cmd == "report":
            from .report import write_slate_report
            print(write_slate_report(store, args.date, args.days))


if __name__ == "__main__":
    main()
