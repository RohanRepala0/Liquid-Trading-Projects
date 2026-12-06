from datetime import datetime, timedelta, timezone

from liquid_sports_test.inventory import MarketSide
from liquid_sports_test.scheduler import Universe, at_engine_checkpoint, plan_events

TIP_SAT = datetime(2026, 12, 6, 0, 30, tzinfo=timezone.utc)       # BOS@DET
TIP_SUN = datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc)        # a Sunday game, T-24h at 00:00Z


def _game(mid: str, tip: datetime) -> MarketSide:
    return MarketSide(market_id=mid, outcome_id="0", name="X", title="NBA: X vs Y", kind="nba_game",
                      sport="basketball", competition="NBA", tip_utc=tip, ends_at=None,
                      counted_play=None, official_source=None)


def test_merged_event_runs_engine_only_for_games_at_that_checkpoint():
    """2026-12-06 00:00Z merged BOS@DET's T-30m with Sunday's T-24h; only BOS@DET is at T-30m."""
    u = Universe(games=[_game("56977", TIP_SAT), _game("56984", TIP_SUN)], champion=[], comparator=[])
    after = datetime(2026, 12, 5, 23, 59, tzinfo=timezone.utc)
    events = plan_events(u, after, after + timedelta(minutes=5))
    when, label, due = events[0]
    assert set(label.split("+")) >= {"T-30m", "T-24h"} and set(due) == {"56977", "56984"}
    assert at_engine_checkpoint(u, "T-30m", due, when) == ["56977"]
    assert at_engine_checkpoint(u, "T-2h", due, when) == []


def test_one_sweep_with_two_engine_checkpoints_runs_both(monkeypatch):
    """2026-12-06 20:00Z was PHX@HOU's T-30m and MIL@UTA's T-2h; only the T-30m card was logged."""
    from liquid_sports_test import scheduler

    phx_hou = _game("56980", datetime(2026, 12, 6, 20, 30, tzinfo=timezone.utc))
    mil_uta = _game("56981", datetime(2026, 12, 6, 22, 0, tzinfo=timezone.utc))
    u = Universe(games=[phx_hou, mil_uta], champion=[], comparator=[])
    calls = []

    class Done:
        returncode, stdout, stderr = 0, "", ""

    monkeypatch.setattr(scheduler.subprocess, "run", lambda cmd, **kw: calls.append(cmd) or Done())
    monkeypatch.setattr(scheduler, "log", lambda msg: None)
    scheduler.engine_checkpoint(u, "T-30m+T-2h+grid", ["56980", "56981"],
                                datetime(2026, 12, 6, 20, 0, tzinfo=timezone.utc))
    assert [c[c.index("--at") + 1] for c in calls] == ["T-30m", "T-2h"]
