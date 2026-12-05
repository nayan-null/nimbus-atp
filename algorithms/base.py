from __future__ import annotations

import heapq
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from engine.models import Agent, Ticket


@dataclass
class ParamSpec:
    name: str
    type: str  # "float" or "int"
    default: float
    min: float
    max: float
    help: str = ""


class PluginContractError(Exception):
    pass


class QueueAlgorithm(ABC):
    name: str = ""
    description: str = ""
    params: list = []

    def __init__(self, sla: dict, **params):
        self.sla = sla
        self.p = {spec.name: spec.default for spec in self.params}
        self.p.update(params)

    @abstractmethod
    def add_ticket(self, ticket: Ticket, now: float) -> None:
        ...

    @abstractmethod
    def next_ticket(self, agent: Agent, now: float) -> Optional[Ticket]:
        ...

    @abstractmethod
    def queue_snapshot(self, now: float) -> list:
        ...


class HeapQueueAlgorithm(QueueAlgorithm):
    """Shared heap logic for algorithms whose sort key never changes over time.

    Subclasses implement _key(ticket) returning a tuple that ends in the
    ticket id (ids are unique, so the Ticket itself is never compared).
    """

    def __init__(self, sla: dict, **params):
        super().__init__(sla, **params)
        self._h = []

    @abstractmethod
    def _key(self, ticket: Ticket) -> tuple:
        ...

    def add_ticket(self, ticket: Ticket, now: float) -> None:
        heapq.heappush(self._h, (self._key(ticket), ticket))

    def next_ticket(self, agent: Agent, now: float) -> Optional[Ticket]:
        skipped = []
        found = None
        while self._h:
            item = heapq.heappop(self._h)
            if agent.can_handle(item[1].category):
                found = item[1]
                break
            skipped.append(item)
        for item in skipped:
            heapq.heappush(self._h, item)
        return found

    def queue_snapshot(self, now: float) -> list:
        return [t for _, t in sorted(self._h, key=lambda item: item[0])]
