# tests/test_scoring.py
import dataclasses
from metrics.scoring import fitness_score, subscores, grade, DEFAULT_WEIGHTS
from metrics.metrics import compute_metrics, Metrics
from engine.models import Dataset, SimSettings, DEFAULT_SLA
from engine.simulator import simulate
from algorithms.fifo import FIFO
from data.excel_io import WEIGHT_KEYS
from tests.conftest import make_ticket, make_agent

def perfect():
    r = simulate(Dataset([make_ticket("T", 0, "Critical", handle=10)], [make_agent(end=11)], [], {}), FIFO(DEFAULT_SLA), SimSettings())   # utilisation 10/11 >= 0.85 -> subscore 100
    return compute_metrics(r, DEFAULT_SLA)

def test_grade_bands():
    assert [grade(x) for x in (95, 85, 75, 65, 10)] == ["A", "B", "C", "D", "F"]

def test_perfect_run_scores_100():
    score, g, sub = fitness_score(perfect(), DEFAULT_SLA)
    assert score == 100.0 and g == "A" and set(sub) == set(DEFAULT_WEIGHTS)

def test_starvation_subscore():
    m = dataclasses.replace(perfect(), max_low_wait=480)
    assert subscores(m, DEFAULT_SLA)["starvation"] == 50.0

def test_custom_weights_only_one_metric():
    m = dataclasses.replace(perfect(), breach_rate=0.4)
    w = {**{k: 0 for k in DEFAULT_WEIGHTS}, "sla_compliance": 1}
    assert fitness_score(m, DEFAULT_SLA, w)[0] == 60.0

def test_zero_weights():
    assert fitness_score(perfect(), DEFAULT_SLA, {k: 0 for k in DEFAULT_WEIGHTS})[0] == 0.0

# --- additions beyond the brief ---

def test_default_weight_keys_match_excel_weight_keys():
    assert tuple(DEFAULT_WEIGHTS) == tuple(WEIGHT_KEYS)

def test_grade_band_edges():
    assert [grade(x) for x in (90, 89.9, 80, 70, 60, 59.9)] == ["A", "B", "B", "C", "D", "F"]

def test_fairness_only_counts_urgencies_with_two_or_more_tickets():
    m = dataclasses.replace(
        perfect(),
        fairness_by_urgency={"Critical": 0.5, "High": 0.1, "Medium": 1.0, "Low": 1.0},
        wait_by_urgency={"Critical": {"count": 3}, "High": {"count": 1}, "Medium": {"count": 2}, "Low": {"count": 0}},
    )
    assert subscores(m, DEFAULT_SLA)["fairness"] == 75.0

def test_fairness_100_when_no_urgency_has_two_tickets():
    m = dataclasses.replace(perfect(), fairness_by_urgency={"Critical": 0.2},
                            wait_by_urgency={"Critical": {"count": 1}})
    assert subscores(m, DEFAULT_SLA)["fairness"] == 100.0

def test_utilisation_and_throughput_subscores():
    m = dataclasses.replace(perfect(), utilisation=0.425, total=4, completed=3)
    s = subscores(m, DEFAULT_SLA)
    assert s["utilisation"] == 50.0 and s["throughput"] == 75.0

def test_starvation_clamped_at_zero():
    m = dataclasses.replace(perfect(), max_low_wait=5000)
    assert subscores(m, DEFAULT_SLA)["starvation"] == 0.0

def test_weights_are_normalised_and_rounded():
    m = dataclasses.replace(perfect(), breach_rate=0.5)   # sla_compliance 50, others 100
    w = {**{k: 0 for k in DEFAULT_WEIGHTS}, "sla_compliance": 2, "throughput": 1}
    assert fitness_score(m, DEFAULT_SLA, w)[0] == 66.7

def test_empty_dataset_does_not_divide_by_zero():
    r = simulate(Dataset([], [], [], {}), FIFO(DEFAULT_SLA), SimSettings())
    score, g, sub = fitness_score(compute_metrics(r, DEFAULT_SLA), DEFAULT_SLA)
    assert sub["throughput"] == 100.0 and sub["fairness"] == 100.0
    assert 0.0 <= score <= 100.0 and g in "ABCDF"

def test_default_metrics_object_scores():
    score, _, sub = fitness_score(Metrics(), DEFAULT_SLA)
    assert sub["utilisation"] == 0.0 and score == 90.0
