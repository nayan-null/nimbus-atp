from __future__ import annotations

from algorithms.base import HeapQueueAlgorithm
from engine.models import URGENCY_RANK, Ticket


class StrictPriority(HeapQueueAlgorithm):
    name = "Strict Priority"
    description = "Highest urgency first; oldest first within the same urgency."

    def _key(self, t: Ticket) -> tuple:
        return (URGENCY_RANK[t.urgency], t.arrival_time, t.ticket_id)
