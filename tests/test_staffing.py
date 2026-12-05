# tests/test_staffing.py
from engine.models import Dataset, SimSettings, DEFAULT_SLA
from algorithms.fifo import FIFO
from algorithms.priority_aging import PriorityAging
from metrics.staffing import sweep, sweep_roster, erlang_c_agents, erlang_c_wait_prob, peak_arrival_rate
from data.generator import preset_normal_1
from tests.conftest import make_ticket

def test_erlang_c_known_values():
    assert round(erlang_c_wait_prob(2, 1.0), 4) == 0.3333
    assert erlang_c_agents(arrival_rate=1/6, mean_handle=20, target_wait=15) == 5   # a = 3.33 erlangs
    assert erlang_c_agents(0, 20, 15) == 0
    assert erlang_c_agents(0.2, 0, 15) == 0   # zero handle time: no load, no division by zero

def test_sweep_finds_min_and_is_monotonic():
    res = sweep(preset_normal_1(), {"FIFO": (FIFO, {}), "Priority with Aging": (PriorityAging, {})}, SimSettings(), max_agents=6)
    fifo = [r["breach_rate"] for r in res.rows if r["algorithm"] == "FIFO"]
    assert len(fifo) == 6 and all(b <= a + 1e-9 for a, b in zip(fifo, fifo[1:]))
    assert res.min_agents["FIFO"] is not None and 1 <= res.min_agents["FIFO"] <= 6

def test_sweep_no_agents_fallback():   # Review Focus 5
    ds = Dataset([make_ticket("T", 100)], [], [], {})
    agents, events = sweep_roster(ds, 2)
    assert [(a.shift_start, a.shift_end) for a in agents] == [(0, 580), (0, 580)] and events == []
    assert sweep(ds, {"FIFO": (FIFO, {})}, SimSettings(), max_agents=2).min_agents["FIFO"] == 1

def test_sweep_not_met_reports_none():
    ds = Dataset([make_ticket(f"T{i}", 0, "Critical", handle=60) for i in range(5)], [], [], {})
    res = sweep(ds, {"FIFO": (FIFO, {})}, SimSettings(), max_agents=2)
    assert res.min_agents["FIFO"] is None and res.best_k["FIFO"] == 2

def test_failing_algorithm_does_not_raise():
    class Boom(FIFO):
        name = "Boom"
        def __init__(self, sla, **p): raise RuntimeError("bad init")
    res = sweep(preset_normal_1(), {"Boom": (Boom, {}), "FIFO": (FIFO, {})}, SimSettings(), max_agents=2)
    assert res.min_agents["Boom"] is None and res.best_k["Boom"] is None and "bad init" in res.errors["Boom"]
    assert any(r["algorithm"] == "FIFO" for r in res.rows)

def test_peak_rate():
    ds = Dataset([make_ticket(f"T{i}", i) for i in range(30)] + [make_ticket("X", 200)], [], [], {})
    assert peak_arrival_rate(ds) == 0.5
