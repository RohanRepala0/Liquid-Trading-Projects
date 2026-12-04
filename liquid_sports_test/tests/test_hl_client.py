"""Retry rule: back off, retry once, then raise. After a 429 the back-off is at least 60 s."""
import pytest

from liquid_sports_test import hl_client
from liquid_sports_test.hl_client import HLClient, HLError


class FakeResp:
    def __init__(self, status, body, headers=None):
        self.status_code, self.text, self.headers = status, body, headers or {}


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)

    def post(self, *a, **k):
        return self.responses.pop(0)


def test_429_backs_off_at_least_60s_then_succeeds(monkeypatch):
    sleeps = []
    monkeypatch.setattr(hl_client.time, "sleep", sleeps.append)
    c = HLClient(min_interval_s=0, session=FakeSession([FakeResp(429, "null"), FakeResp(200, '{"ok":1}')]))
    body, _, _ = c.outcome_meta()
    assert body == '{"ok":1}'
    assert max(sleeps) >= 60


def test_two_failures_raise(monkeypatch):
    monkeypatch.setattr(hl_client.time, "sleep", lambda s: None)
    c = HLClient(min_interval_s=0, session=FakeSession([FakeResp(500, "null"), FakeResp(500, "null")]))
    with pytest.raises(HLError):
        c.l2book("#547240")
    assert c.calls == 2
