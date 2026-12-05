from __future__ import annotations

from engine.models import Agent, CATEGORIES, DEFAULT_SLA, URGENCY_RANK


def test_constants():
    assert len(CATEGORIES) == 8 and "security_concern" in CATEGORIES
    assert DEFAULT_SLA == {"Critical": 15, "High": 60, "Medium": 240, "Low": 480}
    assert URGENCY_RANK["Critical"] < URGENCY_RANK["Low"]


def test_agent_can_handle():
    assert Agent("A", "A", frozenset({"*"}), 0, 480).can_handle("bug")
    a = Agent("B", "B", frozenset({"bug"}), 0, 480)
    assert a.can_handle("bug") and not a.can_handle("how_to")
