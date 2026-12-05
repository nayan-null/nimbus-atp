from __future__ import annotations

from engine.models import Agent, Ticket


def make_ticket(tid, arrival=0.0, urgency="Low", category="how_to", handle=10.0):
    return Ticket(tid, arrival, urgency, category, handle)


def make_agent(aid="A1", skills=("*",), start=0.0, end=480.0):
    return Agent(aid, aid, frozenset(skills), start, end)
