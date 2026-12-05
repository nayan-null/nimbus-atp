# First In, First Out (FIFO)

## Idea
Serve tickets strictly in the order they arrived. Sort key: `(arrival_time, ticket_id)`. It ignores urgency and handle time entirely, so it is the fairest-looking baseline and the simplest.

Like every built-in algorithm, it skips to the first ticket the agent can handle in its own order (skill routing, A14).

## Pseudocode
```
add_ticket(ticket, now):
    insert ticket into the waiting list, kept sorted by (arrival_time, ticket_id) (bisect.insort)

next_ticket(agent, now):
    for ticket in waiting list, oldest first:
        if agent can handle ticket.category:
            remove ticket from the list
            return ticket
    return None
```

## Flowchart
```mermaid
flowchart TD
    A["next_ticket(agent, now)"] --> B["Look at the oldest waiting ticket"]
    B --> C{"Any ticket left to look at?"}
    C -- "no" --> N["Return None"]
    C -- "yes" --> D{"Agent can handle its category?"}
    D -- "yes" --> R["Remove it and return it"]
    D -- "no" --> E["Move to the next oldest ticket"]
    E --> C
```

## Complexity
add_ticket is O(n) in the worst case (sorted insert with insort; O(log n) search plus list shift, near O(1) when tickets arrive in order). next_ticket is O(1) when the agent can handle the head, and O(n) in the worst case when many tickets at the front are skipped. Memory O(n).

## Strengths
- Very simple and easy to explain.
- No ticket waits behind a later arrival, so nothing starves.
- Predictable for customers.

## Weaknesses
- A Critical ticket waits behind older Low tickets, so critical response is poor.
- Ignores SLAs and handle time, so a long ticket can block many short ones.
