from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from engine.models import Dataset, SimSettings, Ticket

ARRIVE = "ARRIVE"
START = "START"
FINISH = "FINISH"
ABSENCE_START = "ABSENCE_START"
ABSENCE_END = "ABSENCE_END"
SHIFT_START = "SHIFT_START"
SHIFT_END = "SHIFT_END"
QUEUE = "QUEUE"


@dataclass
class Event:
    time: float
    kind: str
    ticket_id: Optional[str] = None
    agent_id: Optional[str] = None
    detail: Optional[str] = None  # "break" or "logoff" on absence events
    queue: Optional[list] = None  # ticket ids, only on QUEUE events


@dataclass
class TicketOutcome:
    ticket: Ticket
    start_time: Optional[float] = None
    finish_time: Optional[float] = None
    agent_id: Optional[str] = None


@dataclass
class SimResult:
    algorithm: str
    dataset: Dataset
    settings: SimSettings
    events: list
    outcomes: dict  # ticket_id -> TicketOutcome
    busy: dict  # agent_id -> [(start, end, ticket_id)]
    absences: dict  # agent_id -> [(start, end, detail)]
    end_time: float
    decision_seconds: list
    run_seconds: float
    failed: bool = False
    error: Optional[str] = None
