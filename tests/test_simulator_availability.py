from engine.models import AgentEvent, Dataset, SimSettings, DEFAULT_SLA
from engine.simulator import simulate
from algorithms.base import QueueAlgorithm
from algorithms.fifo import FIFO
from tests.conftest import make_ticket, make_agent

def run(tickets, agents, events=(), algo=None):
    return simulate(Dataset(list(tickets), list(agents), list(events), {}), algo or FIFO(DEFAULT_SLA), SimSettings())

def test_no_pickup_during_break():
    r = run([make_ticket("T", 12)], [make_agent()], [AgentEvent("A1", "break", 10, 25)])
    assert r.outcomes["T"].start_time == 25
    assert r.absences["A1"] == [(10, 25, "break")]

def test_delayed_break_keeps_full_length():   # R3
    r = run([make_ticket("T1", 0, handle=20), make_ticket("T2", 21)], [make_agent()], [AgentEvent("A1", "break", 10, 25)])
    assert r.absences["A1"] == [(20, 35, "break")]
    assert r.outcomes["T2"].start_time == 35

def test_logoff_temporary_and_permanent():   # R4
    r = run([make_ticket("T", 50)], [make_agent()], [AgentEvent("A1", "logoff", 40, 60)])
    assert r.outcomes["T"].start_time == 60
    r2 = run([make_ticket("T", 50)], [make_agent()], [AgentEvent("A1", "logoff", 40, None)])
    assert r2.outcomes["T"].start_time is None and r2.absences["A1"] == [(40, 480, "logoff")]

def test_finishes_ticket_after_shift_end():   # R5
    r = run([make_ticket("T", 470, handle=30)], [make_agent(end=480)])
    assert r.outcomes["T"].finish_time == 500 and r.end_time == 500

def test_ticket_after_all_shifts_terminates_unserved():   # Review Focus 2
    r = run([make_ticket("Late", 600)], [make_agent(end=480)])
    assert r.outcomes["Late"].start_time is None and not r.failed and r.end_time == 600

def test_no_agents_dataset_runs():   # Review Focus 3
    r = run([make_ticket("T", 5)], [])
    assert r.outcomes["T"].start_time is None and not r.failed

class Cheater(QueueAlgorithm):
    name = "Cheater"; description = "returns a ticket the agent cannot handle"
    def __init__(self, sla, **p): super().__init__(sla, **p); self.q = []
    def add_ticket(self, t, now): self.q.append(t)
    def next_ticket(self, agent, now): return self.q[0] if self.q else None
    def queue_snapshot(self, now): return list(self.q)

def test_contract_violation_marks_run_failed():
    r = run([make_ticket("S", 0, category="security_concern")], [make_agent(skills=("bug",))], algo=Cheater(DEFAULT_SLA))
    assert r.failed and "PluginContractError" in r.error

def test_overlapping_breaks_merge():
    r = run([make_ticket("T", 25)], [make_agent()], [AgentEvent("A1", "break", 10, 30), AgentEvent("A1", "break", 20, 40)])
    assert r.outcomes["T"].start_time == 40 and r.absences["A1"] == [(10, 40, "break")]

def test_two_absences_pending_during_one_ticket():
    r = run([make_ticket("T1", 0, handle=50), make_ticket("T2", 51)], [make_agent()],
            [AgentEvent("A1", "break", 10, 20), AgentEvent("A1", "break", 30, 35)])
    assert r.absences["A1"] == [(50, 65, "break")] and r.outcomes["T2"].start_time == 65

def test_delayed_permanent_logoff_ends_at_shift_end():
    r = run([make_ticket("T", 390, handle=20)], [make_agent()], [AgentEvent("A1", "logoff", 400, None)])
    assert r.absences["A1"] == [(410, 480, "logoff")] and r.end_time == 480

# Carried over from the Task 4 review.
def test_no_pickup_before_shift_start():
    r = run([make_ticket("T", 0)], [make_agent(start=5)])
    assert r.outcomes["T"].start_time == 5

def test_no_pickup_after_shift_end():
    r = run([make_ticket("T", 490)], [make_agent(end=480)])
    assert r.outcomes["T"].start_time is None and not r.failed

def test_absence_and_shift_transitions_logged_in_time_order():
    r = run([make_ticket("T1", 0, handle=50)], [make_agent(end=100)],
            [AgentEvent("A1", "break", 10, 20), AgentEvent("A1", "break", 30, 35)])
    agent_events = [(e.time, e.kind, e.detail) for e in r.events if e.agent_id == "A1" and e.ticket_id is None]
    assert agent_events == [(0, "SHIFT_START", None), (50, "ABSENCE_START", "break"),
                            (65, "ABSENCE_END", "break"), (100, "SHIFT_END", None)]
    times = [e.time for e in r.events]
    assert times == sorted(times)

def test_shift_end_logged_when_agent_actually_leaves():
    r = run([make_ticket("T", 470, handle=30)], [make_agent(end=480)])
    assert [e.time for e in r.events if e.kind == "SHIFT_END"] == [500]

def test_shift_end_logged_once_when_ticket_finishes_exactly_at_shift_end():
    r = run([make_ticket("T", 470, handle=10)], [make_agent(end=480)])
    assert [e.time for e in r.events if e.kind == "SHIFT_END"] == [480]

class Exiter(Cheater):
    name = "Exiter"; description = "calls sys.exit while choosing"
    def next_ticket(self, agent, now):
        import sys
        sys.exit("boom")

def test_sys_exit_in_plugin_marks_run_failed():   # final review Fix 1
    r = run([make_ticket("T", 0)], [make_agent()], algo=Exiter(DEFAULT_SLA))
    assert r.failed is True and "SystemExit" in r.error

def test_permanent_logoff_has_no_absence_end_at_shift_end():   # final review Fix 3
    r = run([make_ticket("T", 50)], [make_agent()], [AgentEvent("A1", "logoff", 40, None)])
    assert not any(e.kind == "ABSENCE_END" for e in r.events)
    agent_events = [e for e in r.events if e.agent_id == "A1" and e.ticket_id is None]
    assert (agent_events[-1].kind, agent_events[-1].time) == ("SHIFT_END", 480)
    assert r.absences["A1"] == [(40, 480, "logoff")]
