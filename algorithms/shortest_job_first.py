from __future__ import annotations

from algorithms.base import HeapQueueAlgorithm
from engine.models import Ticket


class ShortestJobFirst(HeapQueueAlgorithm):
    name = "Shortest Job First"
    description = "The ticket with the shortest handle time is served first."

    def _key(self, t: Ticket) -> tuple:
        return (t.handle_time, t.arrival_time, t.ticket_id)
