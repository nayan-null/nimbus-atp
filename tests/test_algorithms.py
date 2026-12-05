from __future__ import annotations

import pytest

from engine.models import DEFAULT_SLA
from algorithms.fifo import FIFO
from algorithms.strict_priority import StrictPriority
from algorithms.priority_aging import PriorityAging
from algorithms.sla_edf import SlaEdf
from algorithms.shortest_job_first import ShortestJobFirst
from tests.conftest import make_ticket, make_agent


def load(algo, tickets, now=0.0):
    for t in tickets:
        algo.add_ticket(t, now)
    return algo


def test_fifo_order_and_removal():
    a = load(FIFO(DEFAULT_SLA), [make_ticket("T2", 5), make_ticket("T1", 1)])
    assert a.next_ticket(make_agent(), 10).ticket_id == "T1"
    assert a.next_ticket(make_agent(), 10).ticket_id == "T2"
    assert a.next_ticket(make_agent(), 10) is None


def test_strict_priority_urgency_then_arrival():
    a = load(StrictPriority(DEFAULT_SLA), [make_ticket("L", 0, "Low"), make_ticket("C2", 9, "Critical"), make_ticket("C1", 3, "Critical")])
    assert [a.next_ticket(make_agent(), 10).ticket_id for _ in range(3)] == ["C1", "C2", "L"]


def test_aging_low_overtakes_high_after_long_wait():
    # weights: High 300, Low 0; rate 2/min. At now=200: Low(arr 0) = 400, High(arr 190) = 320
    a = load(PriorityAging(DEFAULT_SLA), [make_ticket("L", 0, "Low"), make_ticket("H", 190, "High")])
    assert a.next_ticket(make_agent(), 200).ticket_id == "L"


def test_aging_param_override():
    a = PriorityAging(DEFAULT_SLA, aging_rate=0.0)
    load(a, [make_ticket("L", 0, "Low"), make_ticket("H", 190, "High")])
    assert a.next_ticket(make_agent(), 200).ticket_id == "H"


def test_edf_nearest_deadline():
    # deadlines: Low arr 0 -> 480 ; Medium arr 100 -> 340 ; High arr 300 -> 360
    a = load(SlaEdf(DEFAULT_SLA), [make_ticket("L", 0, "Low"), make_ticket("M", 100, "Medium"), make_ticket("H", 300, "High")])
    assert [a.next_ticket(make_agent(), 300).ticket_id for _ in range(3)] == ["M", "H", "L"]


def test_sjf_shortest_then_arrival():
    a = load(ShortestJobFirst(DEFAULT_SLA), [make_ticket("A", 0, handle=30), make_ticket("B", 5, handle=5), make_ticket("C", 1, handle=5)])
    assert [a.next_ticket(make_agent(), 10).ticket_id for _ in range(3)] == ["C", "B", "A"]


@pytest.mark.parametrize("cls", [FIFO, StrictPriority, PriorityAging, SlaEdf, ShortestJobFirst])
def test_skips_ineligible_and_keeps_it(cls):
    a = load(cls(DEFAULT_SLA), [make_ticket("S", 0, "Critical", "security_concern", 1), make_ticket("B", 50, "Low", "bug", 99)])
    bug_only = make_agent(skills=("bug",))
    assert a.next_ticket(bug_only, 60).ticket_id == "B"
    assert a.next_ticket(bug_only, 60) is None
    assert [t.ticket_id for t in a.queue_snapshot(60)] == ["S"]
