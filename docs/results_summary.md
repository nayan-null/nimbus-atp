# Results summary: baselines on the committed samples

These are the five built-in algorithms on every workbook in `data/samples/`. They use the default settings: skill routing on, default SLA (Critical 15, High 60, Medium 240, Low 480 min) and the default Fitness weights. The numbers come from `tests/golden/baselines.json`, which `tests/test_golden.py` locks. If a preset changes, run `.venv/bin/python -m scripts.build_samples` and refresh this page.

"Breach %" is the overall SLA breach rate. "Critical avg wait" is the mean arrival-to-pickup wait of Critical tickets. "Max Low wait" is the longest wait of any Low ticket (the starvation measure).

## Every sample × algorithm

| Sample | Algorithm | Score | Grade | Breach % | Critical avg wait (min) | Max Low wait (min) |
|---|---|---:|:---:|---:|---:|---:|
| `normal_1` | FIFO | 64.2 | D | 9.6 | 33.2 | 47.7 |
| `normal_1` | Strict Priority | 93.1 | A | 0.0 | 6.6 | 176.7 |
| `normal_1` | Priority with Aging | 78.7 | C | 3.8 | 14.8 | 109.2 |
| `normal_1` | SLA / Earliest Deadline First | 93.1 | A | 0.0 | 6.6 | 176.7 |
| `normal_1` | Shortest Job First | 86.1 | B | 1.9 | 10.6 | 38.0 |
| `normal_2` | FIFO | 64.2 | D | 11.5 | 47.5 | 48.4 |
| `normal_2` | Strict Priority | 91.1 | A | 0.0 | 6.2 | 285.6 |
| `normal_2` | Priority with Aging | 94.2 | A | 0.0 | 6.3 | 141.4 |
| `normal_2` | SLA / Earliest Deadline First | 91.6 | A | 0.0 | 6.2 | 263.8 |
| `normal_2` | Shortest Job First | 69.6 | D | 9.6 | 12.3 | 53.0 |
| `edge_all_on_break` | FIFO | 63.3 | D | 7.3 | 76.6 | 77.7 |
| `edge_all_on_break` | Strict Priority | 60.5 | D | 2.4 | 35.3 | 244.4 |
| `edge_all_on_break` | Priority with Aging | 63.3 | D | 2.4 | 35.3 | 127.7 |
| `edge_all_on_break` | SLA / Earliest Deadline First | 60.5 | D | 2.4 | 35.3 | 244.4 |
| `edge_all_on_break` | Shortest Job First | 60.4 | D | 4.9 | 28.1 | 57.0 |
| `edge_critical_burst` | FIFO | 55.1 | F | 35.6 | 70.7 | 88.1 |
| `edge_critical_burst` | Strict Priority | 69.5 | D | 15.6 | 22.1 | 209.1 |
| `edge_critical_burst` | Priority with Aging | 70.4 | C | 15.6 | 22.1 | 168.8 |
| `edge_critical_burst` | SLA / Earliest Deadline First | 69.5 | D | 15.6 | 22.1 | 209.1 |
| `edge_critical_burst` | Shortest Job First | 69.3 | D | 15.6 | 66.9 | 90.4 |
| `edge_starvation` | FIFO | 66.6 | D | 12.1 | 30.5 | 54.1 |
| `edge_starvation` | Strict Priority | 90.6 | A | 0.0 | 4.2 | 304.1 |
| `edge_starvation` | Priority with Aging | 92.6 | A | 0.0 | 4.4 | 180.1 |
| `edge_starvation` | SLA / Earliest Deadline First | 90.6 | A | 0.0 | 4.2 | 304.1 |
| `edge_starvation` | Shortest Job First | 74.4 | C | 17.2 | 26.8 | 55.6 |
| `edge_no_skill` | FIFO | 89.9 | B | 2.4 | 0.1 | 20.6 |
| `edge_no_skill` | Strict Priority | 89.2 | B | 2.4 | 1.6 | 43.8 |
| `edge_no_skill` | Priority with Aging | 89.2 | B | 2.4 | 1.6 | 43.8 |
| `edge_no_skill` | SLA / Earliest Deadline First | 89.2 | B | 2.4 | 1.6 | 43.8 |
| `edge_no_skill` | Shortest Job First | 89.2 | B | 2.4 | 0.2 | 45.8 |
| `edge_quiet` | FIFO | 91.1 | A | 0.0 | 0.0 | 0.0 |
| `edge_quiet` | Strict Priority | 91.1 | A | 0.0 | 0.0 | 0.0 |
| `edge_quiet` | Priority with Aging | 91.1 | A | 0.0 | 0.0 | 0.0 |
| `edge_quiet` | SLA / Earliest Deadline First | 91.1 | A | 0.0 | 0.0 | 0.0 |
| `edge_quiet` | Shortest Job First | 91.1 | A | 0.0 | 0.0 | 0.0 |
| `kaggle_typical_day` | FIFO | 66.9 | D | 16.7 | 100.7 | 230.1 |
| `kaggle_typical_day` | Strict Priority | 63.3 | D | 9.8 | 13.9 | 558.2 |
| `kaggle_typical_day` | Priority with Aging | 87.4 | B | 8.6 | 5.9 | 301.3 |
| `kaggle_typical_day` | SLA / Earliest Deadline First | 76.0 | C | 3.5 | 8.3 | 426.3 |
| `kaggle_typical_day` | Shortest Job First | 61.9 | D | 7.5 | 21.9 | 587.6 |

## Staffing sweep: Normal 1 and Normal 2

This is `sweep(..., max_agents=8)` with default settings. "Enough agents" means every Critical is picked up within 15 min and at most 5% of tickets breach. Sweep agents handle every category, cover the dataset's shift window (0–480) and copy its break pattern (none for Normal 1, two 15-minute breaks per agent for Normal 2).

| Algorithm | Normal 1: smallest team | Normal 2: smallest team |
|-----------|:-----------------------:|:-----------------------:|
| FIFO | 4 | 4 |
| Strict Priority | 3 | 3 |
| Priority with Aging | 4 | 3 |
| SLA / Earliest Deadline First | 3 | 3 |
| Shortest Job First | 4 | 4 |

**Erlang C estimate (both samples):** the peak hour has 12 arrivals (0.2 per minute) and the mean handle time is 24.0 min, so the offered load is 4.8 erlangs. Reaching 80% of tickets picked up within 15 min needs **7 agents**. Erlang C is pessimistic here for two reasons. It applies the peak-hour rate to the whole day. It also holds 80% of *all* tickets, not just Criticals, to the 15-minute Critical target. The simulation only needs Criticals within 15 min, and lower urgencies can wait up to their own SLA. In the simulation, Strict Priority and SLA/EDF meet the target with 3 agents on both samples, and so does Priority with Aging on Normal 2. FIFO and Shortest Job First need 4. Erlang C can never answer fewer than 5 here: with an offered load of 4.8 erlangs, c must exceed 4.8 for the queue to be stable.

## Takeaways

- **Strict Priority starves Low tickets; aging bounds the wait.** On the starvation flood, Strict Priority and SLA/EDF leave a Low ticket waiting 304 min. Priority with Aging cuts that to 180 min with no breaches, and gets the best score (92.6). FIFO and Shortest Job First keep Low waits short, but they breach 12–17% of tickets and leave Criticals waiting 27–31 min on average.
- **Urgency-aware ordering pays off once the desk is busy.** On Normal 1 and Normal 2, FIFO scores 64.2 (grade D) with 9.6–11.5% breaches. Strict Priority and SLA/EDF reach grade A with no breaches on both samples, and they need 3 agents in the staffing sweep against FIFO's 4. Priority with Aging reaches A (94.2, no breaches, 3 agents) only on Normal 2. On Normal 1 it scores 78.7 (C) with 3.8% breaches and needs 4 agents, because its different earlier picks leave all three agents on long Medium and Low tickets when three Criticals arrive at minutes 242–247. Two of them breach their 15-minute SLA: T032 (arrival 243.0) waits 15.3 min and T033 (arrival 246.8) waits 21.0 min, so 2 of 52 tickets breach (3.8%). Critical avg wait is 14.8 min against Strict Priority's 6.6. Breaks (Normal 2) hurt Shortest Job First most: its score drops from 86.1 to 69.6.
- **Some situations cannot be fixed by ordering.** When every agent is on break, the Critical `TC01` waits 28–77 min under every algorithm, so all five get grade D. The ticket no agent has the skill for stays unserved under every algorithm (the same 2.4% breach). The quiet day scores 91.1 for all five. These failures need roster or skill changes, which the staffing sweep is for.

## Backup recording

In case the live demo fails, the team records the full demo flow on day 3 with macOS **Cmd+Shift+5** (record the browser window). The flow is: Data → load "Normal 1" → Simulate with FIFO → play for about 10 s, step back twice, drag the slider → dashboard. Then Normal 2 with Priority with Aging (agents go on break), "Edge — starvation flood" in Compare with every algorithm, Staffing on Normal 1 (smallest team and the Erlang C box), and a broken workbook upload showing its validation errors. The recording stays outside git (it is too large). Still images of these views are in `docs/screenshots/` and the chart images are in `docs/charts/`.
