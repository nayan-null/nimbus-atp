"""Weighted 0-100 fitness score and A-F grade computed from a run's Metrics."""
from __future__ import annotations

from metrics.metrics import Metrics

# Keys must stay identical to data.excel_io.WEIGHT_KEYS (asserted in tests/test_scoring.py).
DEFAULT_WEIGHTS = {
    "critical_response": 0.30,
    "sla_compliance": 0.25,
    "starvation": 0.15,
    "fairness": 0.10,
    "throughput": 0.10,
    "utilisation": 0.10,
}
TARGET_UTILISATION = 0.85


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _fairness(m: Metrics) -> float:
    vals = [
        f for u, f in m.fairness_by_urgency.items()
        if m.wait_by_urgency.get(u, {}).get("count", 0) >= 2
    ]
    return 100.0 * sum(vals) / len(vals) if vals else 100.0


def subscores(m: Metrics, sla: dict) -> dict:
    """Each component on a 0-100 scale."""
    low_limit = 2 * sla["Low"]
    if low_limit > 0:
        starvation = 100.0 * _clamp01(1 - m.max_low_wait / low_limit)
    else:
        starvation = 100.0 if m.max_low_wait <= 0 else 0.0
    return {
        "critical_response": 100.0 * m.critical_within_sla_frac,
        "sla_compliance": 100.0 * (1 - m.breach_rate),
        "starvation": starvation,
        "fairness": _fairness(m),
        "throughput": 100.0 * m.completed / m.total if m.total else 100.0,
        "utilisation": 100.0 * _clamp01(m.utilisation / TARGET_UTILISATION),
    }


def grade(score: float) -> str:
    """A >= 90, B >= 80, C >= 70, D >= 60, else F."""
    for cutoff, letter in ((90, "A"), (80, "B"), (70, "C"), (60, "D")):
        if score >= cutoff:
            return letter
    return "F"


def fitness_score(m: Metrics, sla: dict, weights: dict = DEFAULT_WEIGHTS) -> tuple:
    """(score rounded to 0.1, grade, subscores); weights are normalised by their sum."""
    sub = subscores(m, sla)
    total_w = sum(weights.get(k, 0) for k in sub)
    if total_w == 0:
        score = 0.0
    else:
        score = round(sum(weights.get(k, 0) * v for k, v in sub.items()) / total_w, 1)
    return score, grade(score), sub
