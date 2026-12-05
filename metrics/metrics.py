"""Performance and fitness metrics computed from a SimResult."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from engine.event_log import QUEUE, SimResult, TicketOutcome
from engine.models import DEFAULT_SLA, URGENCIES

URGENCY_WAIT_WEIGHT = {"Critical": 8, "High": 4, "Medium": 2, "Low": 1}


def jain_index(values: list) -> float:
    """Jain's fairness index (sum x)^2 / (n * sum x^2); 1.0 when n < 2 or all zero."""
    n = len(values)
    sq = sum(x * x for x in values)
    if n < 2 or sq == 0:
        return 1.0
    return sum(values) ** 2 / (n * sq)


def ticket_wait(o: TicketOutcome, end_time: float) -> float:
    """Arrival to pickup; censored at end_time if never started (R6)."""
    arrival = o.ticket.arrival_time
    if o.start_time is not None:
        return o.start_time - arrival
    return max(0.0, end_time - arrival)


def _sla_for(sla: dict, urgency: str) -> float:
    return sla.get(urgency, DEFAULT_SLA.get(urgency, 0))


def is_breach(o: TicketOutcome, sla: dict, end_time: float) -> Optional[bool]:
    """True/False once decidable; None for an unstarted ticket whose deadline is after end_time."""
    limit = _sla_for(sla, o.ticket.urgency)
    if o.start_time is not None:
        return ticket_wait(o, end_time) > limit
    if o.ticket.arrival_time + limit <= end_time:
        return True
    return None


@dataclass
class Metrics:
    total: int = 0
    completed: int = 0
    unfinished: int = 0
    never_started: int = 0
    avg_wait: float = 0.0
    max_wait: float = 0.0
    avg_turnaround: float = 0.0
    wait_by_urgency: dict = field(default_factory=dict)
    throughput_per_hour: float = 0.0
    utilisation: float = 0.0
    utilisation_by_agent: dict = field(default_factory=dict)
    max_queue_len: int = 0
    avg_queue_len: float = 0.0
    breach_rate: float = 0.0
    breach_rate_by_urgency: dict = field(default_factory=dict)
    critical_all_within_sla: bool = True
    critical_within_sla_frac: float = 1.0
    max_low_wait: float = 0.0
    n_over_threshold: int = 0
    fairness_by_urgency: dict = field(default_factory=dict)
    urgency_weighted_wait: float = 0.0
    avg_decision_ms: float = 0.0
    run_seconds: float = 0.0
    per_ticket: list = field(default_factory=list)


def _mean(values: list) -> float:
    return sum(values) / len(values) if values else 0.0


def _overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    return max(0.0, min(a1, b1) - max(a0, b0))


def _utilisation(result: SimResult) -> tuple:
    """R7: busy time clipped to the shift / (shift length - absence clipped to the shift)."""
    by_agent = {}
    total_busy = 0.0
    total_avail = 0.0
    for agent in result.dataset.agents:
        s0, s1 = agent.shift_start, agent.shift_end
        busy = sum(_overlap(b0, b1, s0, s1) for b0, b1, _ in (result.busy or {}).get(agent.agent_id, []))
        away = sum(_overlap(a0, a1, s0, s1) for a0, a1, _ in (result.absences or {}).get(agent.agent_id, []))
        avail = max(0.0, (s1 - s0) - away)
        by_agent[agent.agent_id] = busy / avail if avail > 0 else 0.0
        total_busy += busy
        total_avail += avail
    overall = total_busy / total_avail if total_avail > 0 else 0.0
    return overall, by_agent


def _queue_stats(events: list, end_time: float) -> tuple:
    """Max length and time-weighted mean length over [0, end_time], from an empty queue at 0."""
    max_len = 0
    area = 0.0
    last_t, last_len = 0.0, 0
    for ev in events or []:
        if ev.kind != QUEUE:
            continue
        length = len(ev.queue or [])
        max_len = max(max_len, length)
        t = min(max(ev.time, last_t), end_time)
        area += last_len * (t - last_t)
        last_t, last_len = t, length
    if end_time > last_t:
        area += last_len * (end_time - last_t)
    avg = area / end_time if end_time > 0 else 0.0
    return max_len, avg


def compute_metrics(result: SimResult, sla: dict, starvation_threshold: float = 240.0) -> Metrics:
    end_time = result.end_time or 0.0
    outcomes = result.outcomes or {}
    tickets = list(result.dataset.tickets)
    rows = []
    for t in tickets:
        o = outcomes.get(t.ticket_id) or TicketOutcome(t)
        rows.append((o, ticket_wait(o, end_time), is_breach(o, sla, end_time)))

    m = Metrics(total=len(rows), run_seconds=result.run_seconds or 0.0)
    waits = [w for _, w, _ in rows]
    m.completed = sum(1 for o, _, _ in rows if o.finish_time is not None)
    m.unfinished = m.total - m.completed
    m.never_started = sum(1 for o, _, _ in rows if o.start_time is None)
    m.avg_wait = _mean(waits)
    m.max_wait = max(waits, default=0.0)
    m.avg_turnaround = _mean([o.finish_time - o.ticket.arrival_time for o, _, _ in rows if o.finish_time is not None])

    for u in URGENCIES:
        uw = [w for o, w, _ in rows if o.ticket.urgency == u]
        ub = [b for o, _, b in rows if o.ticket.urgency == u and b is not None]
        m.wait_by_urgency[u] = {"count": len(uw), "avg": _mean(uw), "max": max(uw, default=0.0)}
        m.breach_rate_by_urgency[u] = sum(ub) / len(ub) if ub else 0.0
        m.fairness_by_urgency[u] = jain_index(uw)

    decided = [b for _, _, b in rows if b is not None]
    m.breach_rate = sum(decided) / len(decided) if decided else 0.0

    crit_ok = [
        o.start_time is not None and w <= _sla_for(sla, "Critical")
        for o, w, _ in rows if o.ticket.urgency == "Critical"
    ]
    m.critical_all_within_sla = all(crit_ok)
    m.critical_within_sla_frac = sum(crit_ok) / len(crit_ok) if crit_ok else 1.0

    m.max_low_wait = max((w for o, w, _ in rows if o.ticket.urgency == "Low"), default=0.0)
    m.n_over_threshold = sum(1 for w in waits if w > starvation_threshold)
    weights = [URGENCY_WAIT_WEIGHT.get(o.ticket.urgency, 1) for o, _, _ in rows]
    m.urgency_weighted_wait = (
        sum(k * w for k, w in zip(weights, waits)) / sum(weights) if weights else 0.0
    )

    first_arrival = min((t.arrival_time for t in tickets), default=end_time)
    hours = (end_time - first_arrival) / 60.0
    m.throughput_per_hour = m.completed / hours if hours > 0 else 0.0

    m.utilisation, m.utilisation_by_agent = _utilisation(result)
    m.max_queue_len, m.avg_queue_len = _queue_stats(result.events, end_time)
    m.avg_decision_ms = _mean(list(result.decision_seconds or [])) * 1000.0

    m.per_ticket = [
        {
            "ticket_id": o.ticket.ticket_id,
            "urgency": o.ticket.urgency,
            "category": o.ticket.category,
            "arrival": o.ticket.arrival_time,
            "start": o.start_time,
            "finish": o.finish_time,
            "wait": w,
            "breach": b,
            "agent_id": o.agent_id,
        }
        for o, w, b in rows
    ]
    return m
