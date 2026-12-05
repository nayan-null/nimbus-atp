from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

URGENCIES = ("Critical", "High", "Medium", "Low")
URGENCY_RANK = {u: i for i, u in enumerate(URGENCIES)}
CATEGORIES = (
    "how_to",
    "account_access",
    "performance",
    "feature_request",
    "bug",
    "billing_problem",
    "security_concern",
    "other",
)
DEFAULT_SLA = {"Critical": 15, "High": 60, "Medium": 240, "Low": 480}


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    arrival_time: float
    urgency: str
    category: str
    handle_time: float
    source: str = "generated"
    description: str = ""


@dataclass(frozen=True)
class Agent:
    agent_id: str
    name: str
    skills: frozenset
    shift_start: float
    shift_end: float

    def can_handle(self, category: str) -> bool:
        return "*" in self.skills or category in self.skills


@dataclass(frozen=True)
class AgentEvent:
    agent_id: str
    event_type: str  # "break" or "logoff"
    start_time: float
    end_time: Optional[float]


@dataclass
class Dataset:
    tickets: list
    agents: list
    events: list
    config: dict


@dataclass
class SimSettings:
    skill_routing: bool = True
    sla: dict = field(default_factory=lambda: dict(DEFAULT_SLA))
