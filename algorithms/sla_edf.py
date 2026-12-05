from __future__ import annotations

from algorithms.base import HeapQueueAlgorithm
from engine.models import URGENCY_RANK, Ticket


class SlaEdf(HeapQueueAlgorithm):
    name = "SLA / Earliest Deadline First"
    description = "The ticket whose SLA deadline (arrival + SLA) is nearest is served first."

    def _key(self, t: Ticket) -> tuple:
        return (
            t.arrival_time + self.sla[t.urgency],
            URGENCY_RANK[t.urgency],
            t.arrival_time,
            t.ticket_id,
        )
