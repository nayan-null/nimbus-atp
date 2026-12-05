# =============================================================================
# NimbusDesk plugin template
#
# How to use this file:
#   1. Copy it to algorithms/<your_name>.py
#      (NO leading underscore: files starting with "_" are never loaded,
#      which is why this template does not show up in the app).
#   2. Rename the class (MyAlgorithm) and change `name` to something unique.
#   3. Use ABSOLUTE IMPORTS ONLY, e.g. `from algorithms.base import ...` and
#      `from engine.models import ...`. Relative imports (`from .base import`)
#      will fail to load.
#   4. Fill in the four methods below (replace each `# TODO`).
#   5. Run the contract tests:
#          .venv/bin/python -m pytest tests/test_plugin_contract.py
#   6. Press "Reload algorithms" in the app.
#
# Full guide: docs/plugin_guide.md
# =============================================================================
from __future__ import annotations

from typing import Optional

from algorithms.base import ParamSpec, QueueAlgorithm  # noqa: F401  (ParamSpec is for `params`)
from engine.models import Agent, Ticket


class MyAlgorithm(QueueAlgorithm):
    # Shown in the algorithm picker. Must be unique across all plugins.
    name = "My Algorithm"
    # One sentence explaining how your algorithm picks the next ticket.
    description = "TODO: describe how this algorithm chooses the next ticket."

    # Optional tunable parameters. Each one appears as a number input in the app,
    # and its value is available as self.p["<name>"]. Uncomment to use:
    #
    # params = [
    #     ParamSpec("aging_rate", "float", 2.0, 0.0, 50.0, "points per waiting minute"),
    # ]
    #     ParamSpec(name, type ("float" or "int"), default, min, max, help text)
    #     Rule: min <= default <= max.

    def __init__(self, sla: dict, **params):
        """Set up your empty waiting queue.

        Receives: `sla`, a dict of urgency -> minutes allowed from arrival to
        pickup (stored for you as self.sla), and the parameter values
        (stored for you as self.p). Always call super().__init__ first.
        Must return: nothing.

        Your queue must let next_ticket filter with
        `agent.can_handle(t.category)`, remove the ticket it returns, and
        break ties by arrival_time then ticket_id.
        """
        super().__init__(sla, **params)
        self._q = []  # TODO: pick a data structure (list, heap, dict, ...)

    def add_ticket(self, ticket: Ticket, now: float) -> None:
        """A new ticket has arrived and must wait in your queue.

        Receives: the Ticket and the current time `now` (minutes).
        Must return: nothing. Just store the ticket.

        Notes:
          - Do not filter here. Filtering with `agent.can_handle(t.category)`
            happens in next_ticket, when you know which agent is asking.
          - Every ticket you store must later be returned at most once:
            next_ticket must remove the ticket you return.
          - Keep what you need to break ties: arrival_time then ticket_id.
        """
        # TODO
        raise NotImplementedError

    def next_ticket(self, agent: Agent, now: float) -> Optional[Ticket]:
        """An agent is free: choose the ticket they should work on next.

        Receives: the free Agent and the current time `now` (minutes).
        Must return: one waiting Ticket, or None if nothing suits this agent.

        Rules:
          - Only consider tickets the agent can handle: filter with
            `agent.can_handle(t.category)`. Returning any other ticket
            fails the whole run.
          - Remove the ticket you return from your queue, so it is never
            returned twice.
          - Ties: break them by arrival_time, then ticket_id, so results
            are always the same (deterministic).
        """
        # TODO
        raise NotImplementedError

    def queue_snapshot(self, now: float) -> list:
        """Show the waiting tickets, in the order you would serve them.

        Receives: the current time `now` (minutes).
        Must return: a list of every Ticket still waiting (none removed,
        none added), best first. Do not change the queue here.

        Notes:
          - Do not filter with `agent.can_handle(t.category)` here: the
            snapshot shows the whole queue, whoever can handle it.
          - Do not remove the ticket you return here; only next_ticket removes.
          - Ties: arrival_time then ticket_id.
        """
        # TODO
        raise NotImplementedError
