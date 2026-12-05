# tests/test_simulator.py
from engine.models import Dataset, SimSettings, DEFAULT_SLA
from engine.simulator import simulate
from algorithms.fifo import FIFO
from algorithms.strict_priority import StrictPriority
from tests.conftest import make_ticket, make_agent

def run(tickets, agents, events=(), algo=FIFO, **s):
    return simulate(Dataset(list(tickets), list(agents), list(events), {}), algo(DEFAULT_SLA), SimSettings(**s))

def test_single_ticket_lifecycle():
    r = run([make_ticket("T1", 5, handle=10)], [make_agent()])
    o = r.outcomes["T1"]
    assert (o.start_time, o.finish_time, o.agent_id) == (5, 15, "A1")
    assert [e.kind for e in r.events if e.ticket_id == "T1"] == ["ARRIVE", "START", "FINISH"]

def test_waits_when_busy():
    r = run([make_ticket("T1", 0, handle=10), make_ticket("T2", 1, handle=10)], [make_agent()])
    assert r.outcomes["T2"].start_time == 10

def test_priority_used_on_dispatch():
    ts = [make_ticket("X", 0, handle=10), make_ticket("L", 1, "Low"), make_ticket("C", 2, "Critical")]
    r = run(ts, [make_agent()], algo=StrictPriority)
    assert r.outcomes["C"].start_time == 10 and r.outcomes["L"].start_time == 20

def test_free_agents_offered_in_agent_id_order():
    r = run([make_ticket("T1", 0)], [make_agent("B"), make_agent("A")])
    assert r.outcomes["T1"].agent_id == "A"

def test_skill_routing_and_switch_off():
    ts = [make_ticket("S", 0, category="security_concern")]
    on = run(ts, [make_agent(skills=("bug",))])
    assert on.outcomes["S"].start_time is None
    off = run(ts, [make_agent(skills=("bug",))], skill_routing=False)
    assert off.outcomes["S"].start_time == 0

def test_same_time_finish_then_arrival_then_dispatch():
    # finish at 10 and an arrival at 10: R2 order -> agent is free and takes the new ticket at 10
    r = run([make_ticket("T1", 0, handle=10), make_ticket("T2", 10)], [make_agent()])
    assert r.outcomes["T2"].start_time == 10

def test_queue_events_logged_on_change():
    r = run([make_ticket("T1", 0, handle=10), make_ticket("T2", 1)], [make_agent()])
    qs = [e.queue for e in r.events if e.kind == "QUEUE"]
    assert ["T2"] in qs and qs[-1] == []

def test_deterministic():
    ts = [make_ticket(f"T{i}", i * 0.5, ["Low", "High", "Critical"][i % 3], handle=7) for i in range(30)]
    a = run(ts, [make_agent("A"), make_agent("B")], algo=StrictPriority)
    b = run(ts, [make_agent("A"), make_agent("B")], algo=StrictPriority)
    assert [(e.time, e.kind, e.ticket_id, e.agent_id) for e in a.events] == [(e.time, e.kind, e.ticket_id, e.agent_id) for e in b.events]

def test_plugin_contract_violation_fails_run_with_partial_result():
    class Rogue(FIFO):
        def next_ticket(self, agent, now):
            return make_ticket("GHOST", now)
    r = run([make_ticket("T1", 0)], [make_agent()], algo=Rogue)
    assert r.failed and r.error.startswith("PluginContractError")
    assert [e.kind for e in r.events if e.ticket_id == "T1"] == ["ARRIVE"]

def test_empty_dataset_does_not_raise():
    r = run([], [])
    assert not r.failed and r.end_time == 0 and r.events == []
