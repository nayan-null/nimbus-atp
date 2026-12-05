"""Contract tests run against EVERY algorithm in algorithms/, built-in or team plugin.

Drop a new plugin file into algorithms/ and these tests pick it up automatically.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from algorithms.base import ParamSpec
from algorithms.registry import discover_algorithms
from engine.models import CATEGORIES, DEFAULT_SLA, URGENCIES, Dataset, SimSettings
from engine.simulator import simulate
from tests.conftest import make_agent, make_ticket

_FOUND, _ERRORS = discover_algorithms(Path("algorithms"))
ALGOS = sorted(_FOUND.items())

contract = pytest.mark.parametrize("cls", [c for _, c in ALGOS], ids=[n for n, _ in ALGOS])


def _mixed_tickets(n=40):
    return [
        make_ticket("T%02d" % i, arrival=i * 3.0, urgency=URGENCIES[i % 4],
                    category=CATEGORIES[i % 8], handle=5.0 + (i % 7))
        for i in range(n)
    ]


def _run(cls):
    agents = [make_agent("A%d" % i, end=480.0) for i in range(1, 4)]
    data = Dataset(_mixed_tickets(), agents, [], {})
    return simulate(data, cls(DEFAULT_SLA), SimSettings())


def test_no_plugin_load_errors():
    assert not _ERRORS, "Plugin load errors:\n" + "\n".join("%s: %s" % (e.file, e.message) for e in _ERRORS)


@contract
def test_returns_only_eligible(cls):
    algo = cls(DEFAULT_SLA)
    algo.add_ticket(make_ticket("S", 0, "Critical", "security_concern"), 0)
    algo.add_ticket(make_ticket("B", 1, "Low", "bug"), 1)
    picked = algo.next_ticket(make_agent(skills=("bug",)), 2)
    assert picked is not None and picked.ticket_id == "B"


@contract
def test_removes_returned_ticket(cls):
    algo = cls(DEFAULT_SLA)
    for i in range(5):
        algo.add_ticket(make_ticket("T%d" % i, i, URGENCIES[i % 4]), i)
    ids = []
    for _ in range(5):
        picked = algo.next_ticket(make_agent(), 10)
        assert picked is not None, "next_ticket returned None while eligible tickets were waiting"
        ids.append(picked.ticket_id)
    assert len(set(ids)) == 5


@contract
def test_none_on_empty(cls):
    assert cls(DEFAULT_SLA).next_ticket(make_agent(), 0) is None


@contract
def test_none_when_nothing_eligible(cls):
    algo = cls(DEFAULT_SLA)
    algo.add_ticket(make_ticket("S", 0, "Critical", "security_concern"), 0)
    assert algo.next_ticket(make_agent(skills=("bug",)), 1) is None
    assert [t.ticket_id for t in algo.queue_snapshot(1)] == ["S"]


@contract
def test_snapshot_matches_contents(cls):
    algo = cls(DEFAULT_SLA)
    for i in range(6):
        algo.add_ticket(make_ticket("T%d" % i, i, URGENCIES[i % 4]), i)
    taken = {algo.next_ticket(make_agent(), 10).ticket_id for _ in range(2)}
    left = {"T%d" % i for i in range(6)} - taken
    snapshot = algo.queue_snapshot(10)
    assert len(snapshot) == len(left), "queue_snapshot lists a ticket twice or misses one"
    assert {t.ticket_id for t in snapshot} == left


@contract
def test_snapshot_does_not_mutate(cls):
    algo = cls(DEFAULT_SLA)
    for i in range(4):
        algo.add_ticket(make_ticket("T%d" % i, i, URGENCIES[i % 4]), i)
    algo.queue_snapshot(10)
    algo.queue_snapshot(10)
    picks = [algo.next_ticket(make_agent(), 10) for _ in range(4)]
    assert all(p is not None for p in picks), "queue_snapshot removed tickets from the queue"
    assert len({p.ticket_id for p in picks}) == 4


@contract
def test_serves_everything_with_capacity(cls):
    result = _run(cls)
    assert not result.failed, result.error
    assert len(result.outcomes) == 40
    assert all(o.finish_time is not None for o in result.outcomes.values())


@contract
def test_deterministic(cls):
    def trace(r):
        return [(tid, o.start_time, o.agent_id) for tid, o in sorted(r.outcomes.items())]
    assert trace(_run(cls)) == trace(_run(cls))


@contract
def test_declares_metadata(cls):
    assert isinstance(cls.name, str) and cls.name.strip()
    assert isinstance(cls.description, str) and cls.description.strip()
    for spec in cls.params:
        assert isinstance(spec, ParamSpec)
        assert spec.type in ("int", "float"), spec.name
        assert spec.min <= spec.default <= spec.max, spec.name
    names = [spec.name for spec in cls.params]
    assert len(names) == len(set(names)), "duplicate parameter names"
