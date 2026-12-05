# tests/test_metrics.py
from engine.models import Dataset, SimSettings, AgentEvent, DEFAULT_SLA, URGENCIES
from engine.simulator import simulate
from algorithms.fifo import FIFO
from algorithms.strict_priority import StrictPriority
from metrics.metrics import compute_metrics, jain_index
from data.generator import preset_normal_1, preset_normal_2
from tests.conftest import make_ticket, make_agent

def m_for(tickets, agents, events=(), algo=FIFO):
    r = simulate(Dataset(list(tickets), list(agents), list(events), {}), algo(DEFAULT_SLA), SimSettings())
    return compute_metrics(r, DEFAULT_SLA)

def test_basic_waits_and_utilisation():
    m = m_for([make_ticket("T1", 0, "Low", handle=60), make_ticket("T2", 0, "Critical", handle=60)], [make_agent(end=240)])
    assert m.total == 2 and m.completed == 2 and m.avg_wait == 30 and m.max_wait == 60
    assert m.wait_by_urgency["Critical"]["max"] == 60 and m.critical_all_within_sla is False
    assert m.utilisation == 0.5 and m.breach_rate == 0.5

def test_censored_unfinished():   # R6
    m = m_for([make_ticket("Late", 600, "Critical")], [make_agent(end=480)])
    assert m.never_started == 1 and m.unfinished == 1 and m.critical_all_within_sla is False
    assert m.max_wait == 0 and m.breach_rate == 0   # deadline 615 > end_time 600 -> not breached

def test_breaks_reduce_available_time():
    m = m_for([make_ticket("T", 0, handle=60)], [make_agent(end=120)], [AgentEvent("A1", "break", 60, 80)])
    assert m.utilisation == 60 / 100

def test_jain():
    assert jain_index([5, 5, 5]) == 1.0 and jain_index([0, 0]) == 1.0 and round(jain_index([1, 0]), 2) == 0.5

def test_empty_dataset():   # Review Focus 3
    m = m_for([], [make_agent()])
    assert m.total == 0 and m.avg_wait == 0 and m.breach_rate == 0 and m.throughput_per_hour == 0
    assert set(m.wait_by_urgency) == set(URGENCIES) and m.wait_by_urgency["Critical"]["count"] == 0

def test_censored_wait_counts_everywhere():   # R6
    ds = Dataset([make_ticket("T1", 0, "Low", handle=100), make_ticket("T2", 10, "Low", handle=10)], [make_agent(end=100)], [], {})
    r = simulate(ds, FIFO(DEFAULT_SLA), SimSettings())
    m = compute_metrics(r, DEFAULT_SLA, starvation_threshold=50)
    assert r.end_time == 100 and m.never_started == 1
    assert m.max_low_wait == 90 and m.max_wait == 90 and m.avg_wait == 45
    assert m.wait_by_urgency["Low"]["avg"] == 45 and m.n_over_threshold == 1
    assert round(m.fairness_by_urgency["Low"], 2) == 0.5 and m.urgency_weighted_wait == 45

def test_normal_presets_load_level():   # R13
    for fn in (preset_normal_1, preset_normal_2):
        m = compute_metrics(simulate(fn(), FIFO(DEFAULT_SLA), SimSettings()), DEFAULT_SLA)
        assert 0.80 <= m.utilisation <= 0.95, (fn.__name__, m.utilisation)

def test_strict_beats_fifo_on_critical_wait():
    ds = preset_normal_1()
    f = compute_metrics(simulate(ds, FIFO(DEFAULT_SLA), SimSettings()), DEFAULT_SLA)
    s = compute_metrics(simulate(ds, StrictPriority(DEFAULT_SLA), SimSettings()), DEFAULT_SLA)
    assert s.wait_by_urgency["Critical"]["avg"] < f.wait_by_urgency["Critical"]["avg"]

def test_tickets_but_no_agents():   # Review Focus 3
    m = m_for([make_ticket("T1", 0, "Critical"), make_ticket("T2", 5, "Low")], [])
    assert m.total == 2 and m.never_started == 2 and m.utilisation == 0 and m.utilisation_by_agent == {}
    assert m.critical_all_within_sla is False and m.critical_within_sla_frac == 0.0

def test_partial_failed_result_does_not_crash():
    from engine.event_log import SimResult
    ds = Dataset([make_ticket("T1", 0), make_ticket("T2", 10)], [make_agent()], [], {})
    r = SimResult("broken", ds, SimSettings(), [], {}, {}, {}, 10.0, [], 0.0, failed=True, error="boom")
    m = compute_metrics(r, DEFAULT_SLA)
    assert m.total == 2 and m.never_started == 2 and m.max_wait == 10 and m.avg_queue_len == 0
