"""Staffing sweep (minimum agents meeting the service target) and Erlang C estimate."""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field
from typing import Optional

from data.generator import make_roster
from engine.models import Dataset, SimSettings
from engine.simulator import simulate
from metrics.metrics import Metrics, compute_metrics


def meets_target(m: Metrics, max_breach: float = 0.05) -> bool:
    """Every Critical within the Critical SLA and at most `max_breach` of tickets breaching (R18)."""
    return m.critical_all_within_sla and m.breach_rate <= max_breach


def sweep_roster(ds: Dataset, k: int) -> tuple:
    """A k-agent all-skills roster covering the dataset's shift window, with its break pattern (R17)."""
    agents = ds.agents
    if agents:
        start = min((a.shift_start for a in agents), default=0.0)
        end = max((a.shift_end for a in agents), default=480.0)
    else:
        start = 0.0
        end = max((t.arrival_time for t in ds.tickets), default=0.0) + 480.0
    breaks = [e for e in ds.events if e.event_type == "break"]
    breaks_per_agent = round(len(breaks) / len(agents)) if agents else 0
    durations = [e.end_time - e.start_time for e in breaks if e.end_time is not None]
    break_len = sum(durations) / len(durations) if durations else 15.0
    return make_roster(k, start, end, breaks_per_agent, break_len)


@dataclass
class SweepResult:
    rows: list
    min_agents: dict
    best_k: dict
    errors: dict = field(default_factory=dict)


def sweep(
    ds: Dataset,
    algorithms: dict,
    settings: SimSettings,
    max_agents: int = 10,
    max_breach: float = 0.05,
) -> SweepResult:
    """Run every algorithm with 1..max_agents agents; `algorithms` is {name: (cls, params)}."""
    rosters = {k: sweep_roster(ds, k) for k in range(1, max_agents + 1)}
    rows, min_agents, best_k, errors = [], {}, {}, {}
    for name, (cls, params) in algorithms.items():
        algo_rows = []
        failed = False
        for k in range(1, max_agents + 1):
            agents, events = rosters[k]
            trial = Dataset(ds.tickets, agents, events, ds.config)
            try:
                result = simulate(trial, cls(settings.sla, **params), settings)
            except (Exception, SystemExit) as exc:  # noqa: BLE001 - a bad algorithm must not break the sweep
                errors[name] = f"{type(exc).__name__}: {exc}"
                failed = True
                break
            if result.failed:
                errors[name] = result.error or "simulation failed"
                failed = True
                break
            m = compute_metrics(result, settings.sla)
            algo_rows.append({
                "algorithm": name,
                "agents": k,
                "breach_rate": m.breach_rate,
                "critical_ok": m.critical_all_within_sla,
                "avg_wait": m.avg_wait,
                "utilisation": m.utilisation,
                "meets": meets_target(m, max_breach),
            })
        rows.extend(algo_rows)
        if failed or not algo_rows:
            min_agents[name] = None
            best_k[name] = None
            continue
        min_agents[name] = next((r["agents"] for r in algo_rows if r["meets"]), None)
        best_k[name] = min(algo_rows, key=lambda r: (r["breach_rate"], r["agents"]))["agents"]
    return SweepResult(rows, min_agents, best_k, errors)


def erlang_c_wait_prob(c: int, a: float) -> float:
    """Erlang C probability that an arrival waits, with c agents and a erlangs offered; 1.0 if c <= a."""
    if c <= a:
        return 1.0
    term = 1.0  # a^k / k!, built iteratively to avoid overflow
    below = 0.0  # sum over k < c
    for k in range(c):
        below += term
        term *= a / (k + 1)
    top = term * c / (c - a)
    return top / (below + top)


def peak_arrival_rate(ds: Dataset) -> float:
    """Most tickets arriving in any clock hour, per minute; 0 with no tickets."""
    counts = Counter(math.floor(t.arrival_time / 60) for t in ds.tickets)
    return max(counts.values(), default=0) / 60


def erlang_c_agents(
    arrival_rate: float,
    mean_handle: float,
    target_wait: float,
    target_level: float = 0.8,
    max_c: int = 50,
) -> Optional[int]:
    """Smallest c whose Erlang C service level (P(wait <= target_wait)) reaches target_level."""
    if arrival_rate <= 0 or mean_handle <= 0:
        return 0
    a = arrival_rate * mean_handle
    for c in range(1, max_c + 1):
        if c <= a:
            continue
        level = 1 - erlang_c_wait_prob(c, a) * math.exp(-(c - a) * target_wait / mean_handle)
        if level >= target_level:
            return c
    return None
