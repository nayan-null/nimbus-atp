# NimbusDesk Queue Simulator — Design

**Date:** 2026-12-05
**Status:** Approved 2026-12-05
**Input:** `user_req.md` (draft requirements) and the brainstorming conversation
**Deadline:** presentation in 4 days. Claude Code does the building.

---

## 1. Intent: why this exists

This is an ATP course final project on Problem Statement 1 (NimbusDesk). NimbusDesk has a small, fixed roster of support agents, tickets arriving over the day with an urgency and a category, and agent availability that changes (breaks, log-offs). The question is **which ticket an agent should pick up next**.

Instead of building one scheduler, the team builds a **test bench**:

1. **Simulate visually:** show tickets arriving, waiting in a queue, and being picked up and processed by agents. This is the centrepiece of the live demo.
2. **Test algorithms:** run any queue algorithm (built-in, or a plugin someone writes in Python) on the same data.
3. **Measure:** score each algorithm on performance and fitness for the job, and compare algorithms side by side.
4. **Find the right staffing:** for a dataset and an algorithm, find the **minimum number of agents** that meets NimbusDesk's service targets.

**Who builds what (decided by the team):**
- **Claude** builds the framework (engine, data, animation, dashboard, compare, staffing) and the **five built-in baseline algorithms**, each with Python code and a flowchart.
- **Claude builds everything in this design**, including all flowcharts and pseudocode (event loop and the five built-ins), the plugin template, guide and contract tests.
- **The team** hooks in its own **proprietary algorithm(s)** later as plugins, using the template, and handles their pseudocode and flowcharts itself. The five built-ins are the baselines the team's algorithm is compared against.
- Status: **approved by the team on 2026-12-05** ("you build everything").

The app has to support a 10-minute presentation graded on: problem statement, assumptions, decomposition (**pseudocode or a flowchart written before coding**), choice of algorithm and justification, a demo (**at least 2 normal cases and 1 edge case**), and AI usage. The comparison and staffing views are the evidence for "why this algorithm over an alternative".

## 2. Goals, non-goals, anti-goals

**Goals**
- Generate test data, or import one real-shaped day from a Kaggle dataset, and save it as an Excel workbook.
- Load any workbook in that format, including hand-edited ones, and run it through a chosen algorithm.
- Animated playback of the queue and agents, with play, pause, step forward and back, speed, and a timeline slider.
- A metrics dashboard after each run, a comparison of several algorithms, and a staffing sweep.
- Plugin algorithms: drop a `.py` file in a folder and it appears in the app.
- Ready-made demo scenarios: Normal 1, Normal 2, and edge cases.

**Non-goals (v1)**
- Preemption: an agent never abandons a ticket mid-way.
- Typing or uploading algorithm code inside the app (plugins are files on disk).
- Weighted Round Robin and Multi-level Feedback Queue algorithms.
- Real-time operation, integration with real ticketing systems, user accounts.
- Machine learning (auto-classifying urgency), duplicate-ticket merging, shift/roster optimisation.
- `customer_tier` / `sla_plan` affecting priority.

**Anti-goals (would be a failure even if it technically works)**
- An animation that is choppy, jumps, or makes the audience wait on page reloads.
- A demo that depends on live typing or random data. Every demo scenario must be one click and give the same result every time.
- A plugin error, or a bad Excel file, that crashes the app on stage.
- Scope creep that eats day 4, which is reserved for slides and rehearsal.

## 3. Constraints

- **Language:** Python 3.9+ (the demo laptop has 3.9.6) for the engine, algorithms, data, metrics and app. JavaScript is allowed only inside the animation component.
- **Run:** `pip install -r requirements.txt` then `streamlit run app.py`. It runs locally on a laptop with no internet needed during the demo.
- **Determinism:** the same dataset, algorithm and parameters always give the same result. Generation is seeded.
- **Scale:** up to about 1,000 tickets and 10 agents per run; a staffing sweep of up to 10 team sizes × 5 algorithms finishes in seconds.
- **Timeline:** day 1: pseudocode and flowchart (before code), then engine, algorithms and data. Day 2: app and animation. Day 3: dashboard, comparison, staffing sweep, tests, demo workbooks. Day 4: slides and rehearsal only.
- **Dataset licence:** Kaggle "Synthetic IT Support Tickets" by Muhammad Ahsan, CC BY 4.0. It must be credited in the README and on a slide.

## 4. Approaches considered

| | Approach | Trade-off | Verdict |
|---|---|---|---|
| **A** | **Streamlit app + embedded HTML5/JS animation component.** Python runs the whole simulation first and produces an event log; a small JS view embedded in the page plays it back. | Smooth motion and instant controls (playback is client-side); dashboards, forms and uploads come free with Streamlit; costs about 300 lines of JS. | **Chosen.** Picked by the team. |
| B | Pure Streamlit/Plotly animation (frames or redraw loop). | Python only, but choppy; Streamlit reruns the page on every click; stepping back is clumsy. | Rejected: violates the "smooth animation" anti-goal. |
| C | FastAPI backend + separate HTML/JS web app. | Full visual control, but two apps, plus hand-built dashboards, forms and uploads. | Rejected: too much for 4 days. |
| — | Desktop app (pygame). | Charts, Excel upload and dashboards are awkward. | Dropped early. |

**Simulation engine:** a custom discrete-event engine (`heapq` + event loop, about 150 lines) instead of **SimPy**. SimPy's priority resources assume static priorities, and aging, deadline-based or arbitrary plugin logic would need workarounds. A custom loop lets a plugin simply answer "which ticket next for this agent?" and produces the event log the animation needs. *(Claude's recommendation; the team accepted it.)*

## 5. What was decided

### 5.1 Data model

Excel workbook with four sheets:

- **`Tickets`**: `ticket_id`, `arrival_time` (minutes from the start of the simulated day), `urgency` (Critical, High, Medium, Low), `category`, `handle_time` (minutes of agent work), optional `source` (generated or kaggle) and `description`.
- **`Agents`**: `agent_id`, `name`, `skills` (comma-separated categories, or `*` for all), `shift_start`, `shift_end` (minutes).
- **`AgentEvents`**: `agent_id`, `event_type` (break, logoff), `start_time`, `end_time`.
- **`Config`**: key/value pairs. The seed, generation parameters, data source, and SLA targets used.

**Categories (shared by generated and Kaggle data):** how_to, account_access, performance, feature_request, bug, billing_problem, security_concern, other. These are the 8 Kaggle `issue_type` values, so skills and comparisons stay consistent across sources.

**Default SLA targets (time from arrival to pickup):** Critical 15 min, High 60 min, Medium 240 min, Low 480 min. They can be changed in the UI.

### 5.2 Three ways to get a dataset

1. **Generate:** parameters: ticket count, day length, agent count, arrival pattern (steady / bursty / peak hours), urgency mix, category mix, break frequency, seed. Plus presets:
   - **Normal 1:** steady mixed load, all agents available.
   - **Normal 2:** the same load, with agents taking staggered breaks.
   - **Edge cases (at least):** all agents on break when a Critical arrives; a burst of Criticals; a flood of Low tickets followed by a stream of higher-priority ones (starvation); a ticket whose category no on-shift agent can handle; an empty or near-empty queue.
2. **Import a Kaggle day:** read `data/raw/kaggle_it_support_tickets/synthetic_it_support_tickets.csv`, which is never modified. The user picks a date, or the app suggests a typical day (about 68 tickets).
   - `created_at` becomes `arrival_time` (minutes since midnight of that day).
   - `priority` low/medium/high/urgent becomes Low/Medium/High/**Critical**.
   - `issue_type` becomes `category`.
   - `handle_time` is drawn per category from a seeded distribution (for example how_to about 10 min, bug about 45 min). The dataset's `resolution_time_hours` is **not** used: it's total elapsed time including waiting, and it's blank for about 40% of rows.
   - Agents and breaks are generated (the dataset has none).
   - Known property: Kaggle arrivals are spread evenly across 24 hours (no peak), so the peak-hours scenario comes from the generator.
3. **Load Excel:** any workbook in the format above. It's validated (missing sheets or columns, wrong types, unknown urgency or category, events naming unknown agents, negative times), and problems are listed clearly instead of crashing.

### 5.3 Simulation rules

- Discrete-event simulation on a simulated clock in minutes. The event types are: ticket arrives, agent finishes a ticket, break or log-off starts, break ends, shift starts or ends.
- When a ticket arrives it goes to the algorithm (`add_ticket`). Whenever an agent is free and the queue isn't empty, the engine asks the algorithm `next_ticket(agent, now)`. The algorithm returns a ticket that agent can handle, or nothing.
- **Skill routing is on by default**: an agent only takes tickets in their skills. There's a UI switch to turn it off (all agents handle everything).
- **No preemption:** an agent who is due a break or log-off finishes the current ticket first, and the break starts late.
- One agent works one ticket at a time, from start to finish. Handling time is exactly `handle_time`.
- When several agents are free at the same moment, they are offered tickets in a fixed order (by `agent_id`), so results are deterministic.
- Ties within an algorithm are broken by arrival time, then `ticket_id`.
- The simulation runs until all tickets are done or the last agent's shift ends. Unfinished tickets are reported, not dropped.
- The engine writes an **event log**: time, event type, ticket, agent, and a snapshot of the queue order after the event. It's the single source for both the animation and the metrics.

### 5.4 Plugin algorithms

- Base class `QueueAlgorithm` in `algorithms/base.py`: `name`, `description`, optional `params` (name, type, default, range, shown in the UI as inputs), `add_ticket(ticket, now)`, `next_ticket(agent, now) -> Ticket | None`, `queue_snapshot(now) -> list[Ticket]` (current order for display).
- Any `.py` file in `algorithms/` that defines a subclass is discovered at startup and with a "Reload algorithms" button. Files starting with `_` (like `_template.py`) are ignored.
- A plugin that fails to import, lacks a method, or throws during a run is shown as an error in the UI. That run is marked failed; other algorithms and the app keep working.
- **Built-in algorithms:** FIFO; Strict Priority (urgency, then arrival); Priority with Aging (score = urgency weight + waiting minutes × aging rate, configurable); SLA / Earliest Deadline First (deadline = arrival + SLA target for its urgency); Shortest Job First (shortest `handle_time`).
- **The five built-ins are written by Claude**, each with a Mermaid flowchart in `docs/algorithms/<name>.md`. They double as worked examples for the team.
- **Kit for the team's proprietary algorithms:**
  - `algorithms/_template.py`: the class skeleton with every required method, docstrings saying exactly what each receives and must return (including skill filtering and removing the returned ticket), how to declare UI parameters, and `TODO` markers.
  - `docs/plugin_guide.md`: a step-by-step guide covering the interface, the Ticket and Agent fields available, the rules the engine enforces (R8), how to test, and how the plugin appears in the app.
  - `tests/test_plugin_contract.py`: a **generic contract test suite that runs against every algorithm file in `algorithms/`**, the team's included. It checks: returns only eligible tickets; never returns the same ticket twice; returns `None` on an empty or ineligible queue; every ticket is eventually served when capacity allows; deterministic results; `queue_snapshot` matches its contents. Running `pytest` tells the team whether their plugin is safe to demo.
  - `docs/algorithms/_flowchart_template.md`: a skeleton for the team's own pseudocode and flowchart, in the same format as the built-ins.

### 5.5 Visual simulation (HTML5 component)

- It's fed the event log as JSON. All playback happens in the browser, with no Streamlit reruns while playing.
- **Layout:** a queue area on the left (ticket cards in queue order, coloured by urgency, labelled with ID and category), agent desks on the right (name, status Idle / Busy / On break / Logged off, current ticket card with a progress bar), and a completed counter or tray.
- **Motion:** cards slide into the queue on arrival, the queue re-orders visibly, a card moves from the queue to a desk on pickup, and leaves on completion. An SLA-breached ticket gets a visible marker.
- **Controls:** play, pause, step forward and back one event, reset, speed (for example 1–60 simulated minutes per second), and a timeline slider. A live simulated clock and counters (waiting / in progress / done).
- Hovering over a card shows arrival time, wait time, urgency, category and agent.

### 5.6 Metrics, score and dashboard

Shown after each run, in Streamlit with Plotly:

- **Performance:** wait (arrival to pickup), average and max, overall and per urgency; turnaround (arrival to completion); throughput (tickets per hour); utilisation (busy ÷ available time) per agent and overall; queue length over time (max, average); tickets left unfinished.
- **Fitness for the job:** SLA breach rate per urgency; starvation (longest Low wait, number of tickets waiting over a threshold); fairness within each urgency (Jain's index of waits); urgency-weighted average wait.
- **Cost:** average time per `next_ticket` call, total run time.
- **Fitness Score (0–100)** with a letter grade A–F. The default weights: Critical response 30%, SLA compliance 25%, starvation 15%, fairness 10%, throughput 10%, utilisation 10%. The weights can be changed in the UI.
- **Charts:** wait by urgency (box plot), queue length over time, utilisation per agent, agent timeline (Gantt).

### 5.7 Compare mode

Run several algorithms on the same dataset. It shows a side-by-side metrics table, ranked by Fitness Score, and grouped charts (such as wait by urgency per algorithm).

### 5.8 Staffing sweep

- For a dataset and one or more algorithms, the app re-runs the simulation with 1 … N agents (N up to 10, adjustable).
- Sweep agents **handle all categories** and follow the dataset's break pattern (or a generated one), so the sweep tests team size, not skill mix.
- **"Enough agents" (default, adjustable):** every Critical ticket picked up within 15 minutes, **and** no more than 5% of all tickets breaching their SLA.
- **Output:** a chart of agents against SLA breach rate, average wait and utilisation per algorithm, with the smallest team that meets the target marked (for example "Priority with Aging: 3 agents; FIFO: 5").
- **Erlang C cross-check:** a theoretical agent estimate from the dataset's arrival rate, mean handling time and the Critical target, shown next to the simulated answer. It's a presentation talking point ("theory says 3, the simulation says 4 once breaks are included").

### 5.9 App layout

A Streamlit app with sections (tabs or sidebar pages): **Data** (generate / import Kaggle / load / save to Excel, with a preview of the sheets), **Simulate** (pick algorithm and parameters, run, animation, then the dashboard), **Compare**, **Staffing**. The sidebar holds global settings: skill routing on or off, SLA targets, score weights.

### 5.10 Project layout

```
app.py
engine/        models.py, simulator.py, event_log.py
algorithms/    base.py, fifo.py, strict_priority.py, priority_aging.py,
               sla_edf.py, shortest_job_first.py, _template.py
data/          generator.py, kaggle_import.py, excel_io.py,
               raw/kaggle_it_support_tickets/, samples/ (demo workbooks)
metrics/       metrics.py, scoring.py, staffing.py (sweep + Erlang C)
ui/            components/queue_view/ (HTML/JS), dashboard.py
tests/         pytest: engine, each algorithm, metrics, excel validation
docs/          assumptions, pseudocode/flowchart, plugin guide, AI-usage log
```

### 5.11 Presentation support

- `docs/` holds the assumptions list and the flowcharts, **written before any code**. Claude writes the event-loop flowchart and the pseudocode and flowchart for each built-in algorithm. The team writes the pseudocode and flowchart for its proprietary algorithm(s) when it adds them. Because Claude authored the framework's decomposition, `docs/ai_usage.md` says so plainly for rubric item 6.
- `data/samples/` holds committed workbooks for Normal 1, Normal 2, at least one edge case, and one Kaggle day, so the demo is one click per case.
- An AI-usage log in `docs/` records where Claude was used.

## 6. Detailed rules settled after the builder review

These came out of a review by six independent builder perspectives. All are **Claude's calls** unless marked otherwise; the team can override any of them.

**Time and events**
- **R1. Time units:** times are minutes, stored as floats and rounded to 0.1 min on import or generation. Kaggle `created_at` keeps its seconds as a fraction. Excel accepts minutes or `HH:MM`.
- **R2. Same-time events:** all events at one timestamp are applied first, in this order: completions → break ends / shift starts → break or log-off starts / shift ends → arrivals. Dispatch then runs once, offering tickets to free agents in `agent_id` order.
- **R3. Delayed breaks:** a break that starts late (the agent was finishing a ticket) keeps its full length, so it also ends late.
- **R4. Log-off:** an `AgentEvent` of type `logoff` with an `end_time` is a temporary absence (logged back on at `end_time`). A blank `end_time` means logged off for the rest of the shift. Events are clipped to the shift; validation warns about any part outside it.
- **R5. End of run:** an agent working at their `shift_end` finishes that ticket (overtime is not counted as available time). The run's end time is the later of the last event and the last shift end: the clock does not stop early when every ticket is done, so every algorithm is measured over the same window. *(Refined during planning.)*

**Unfinished tickets in the metrics**
- **R6.** A ticket never picked up gets a censored wait (end of run minus arrival), which counts in every wait, starvation and fairness metric. It counts as an SLA breach if its deadline is at or before the end of the run; otherwise it is reported as unfinished but not breached. A never-picked-up Critical always fails the "every Critical within 15 min" staffing rule. The unfinished count is on the dashboard and lowers the throughput sub-score.
- **R7. Utilisation:** busy time ÷ (shift length − break time actually taken).

**Plugin contract**
- **R8.** The plugin filters by `agent.skills` and removes the ticket it returns from its own structure. The engine checks that the returned ticket is waiting and eligible. A bad return or an exception marks the run **failed**, with the plugin's error shown. When skill routing is off, the engine gives every agent `skills='*'`, so plugins need no flag. The built-ins skip to the first eligible ticket in their own order.
- **R9.** SJF sees the exact `handle_time`, which is an assumption that flatters it (stated on the slide). Its weakness, starving long tickets, is part of the comparison story.
- **R10. Algorithm parameters:** each algorithm declares defaults. Priority with Aging uses urgency weights Critical 1000 / High 300 / Medium 100 / Low 0 and an aging rate of 2 points per waiting minute. Compare and Staffing use the parameters currently set for each algorithm on the Simulate tab. Running one algorithm twice with different settings is out of scope.

**Datasets and demo scenarios**
- **R11. Presets:** demo scenarios are **committed workbooks in `data/samples/`**, loaded with one click, so the demo never regenerates on stage. They are built by **scripted scenario functions** in `data/generator.py` (one per preset, fixed seed). The edge cases are placed by hand in code, for example a Critical at t=120 while every agent has a break covering t=110–140. The general random generator is separate.
- **R12. Default skills:** in presets every agent has `*`, except the "category nobody can handle" edge case. The generator has an optional partial-skills setting.
- **R13. Load level:** the Normal presets are tuned to roughly 85–90% utilisation with the default team size, so the algorithms visibly differ.
- **R14. Kaggle day:** the simulated day covers 0–1440 minutes with round-the-clock staggered 8-hour shifts, and the agent count is an import parameter (default 3). Breaks come from the same rule as the generator, with no load multiplier. It's presented as "real-shaped data imports and runs correctly"; the main algorithm evidence comes from Normal 1, Normal 2 and the edge cases.
- **R15. Excel validation:** urgency and category are trimmed and case-normalised. Unknown urgency or category, duplicate `ticket_id`, and missing or negative times are **errors** that block the run. Overlapping events and events outside a shift are **warnings**. `AgentEvents` and `Config` are optional. All problems are listed together.
- **R16. Config versus sidebar:** loading a workbook copies its `Config` (SLA targets, routing, weights) into the sidebar. Runs always use what the sidebar shows. Saving writes the sidebar back to `Config`.

**Staffing sweep and Erlang C**
- **R17. Sweep roster:** a fresh roster is generated for each k = 1…N. Each agent has `*` skills and covers the dataset's whole coverage window (earliest shift start to latest shift end). Breaks follow the dataset's average breaks per agent, evenly staggered across agents so they never line up. It's deterministic, and results should improve (or stay the same) as k grows.
- **R18.** The "within 15 min" threshold follows the Critical SLA in the sidebar. If no k up to N meets the target, the sweep shows "not met up to N agents" and highlights the best k.
- **R19. Erlang C:** M/M/c on all traffic, using the peak-hour arrival rate and mean handle time, targeting 80% of tickets waiting 15 minutes or less, with no allowance for breaks. The inputs are shown next to the result. The gap to the simulated answer is explained by breaks and priority ordering.

**Animation and UI**
- **R20. Animation scale:** smooth, card-by-card animation is guaranteed for demo-sized datasets (about 200 tickets or fewer), and the committed samples stay in that range. For larger runs, the metrics stay correct while the queue view shows the first ~30 cards plus "+k more", and motion is switched off at high speed. The event log stores queue changes rather than a full snapshot for every event.
- **R21. Out-of-date runs:** the last run is kept in session state. Changing a setting shows an "out of date — press Run" banner, and the app never re-runs automatically. The component payload is cached per run so unrelated Streamlit reruns don't restart playback.
- **R22. Screen and offline use:** designed for a 1280×720 projector (component about 600 px high). All JavaScript is bundled locally, with no CDN, so the app works offline.

**Presentation and submission**
- **R23. Algorithm story:** the team's proprietary algorithm is compared against the five baselines on the same committed samples. The default Fitness weights are **frozen before** the comparison is run, so the result isn't tuned after the fact. The starvation flood is the main edge case (Strict Priority starves Low; a good algorithm bounds the Low wait). Day 3 records the final Compare and Staffing numbers. Golden tests lock the baselines' results on the committed samples.
- **R24. Order-of-work evidence:** `git init`, then the first commit contains only `docs/` (assumptions, Claude's flowcharts) before any code exists. The team commits its own pseudocode and flowchart before its plugin code.
- **R25. Other materials:** Claude produces the README (setup, usage, data format, metric definitions, CC BY 4.0 credit), `docs/assumptions.md`, `docs/plugin_guide.md`, exported chart PNGs, a results summary in Markdown, and an entry in `docs/ai_usage.md` for each task Claude did (framework, built-ins, flowcharts, templates). The team builds the slides and logs its own AI use.
- **R27. Live plugin:** no plugin is added live on stage by default. The team's algorithm is already in `algorithms/` and passes the contract tests before the demo. The team can choose to show the "drop in a file, press Reload" step if rehearsed.
- **R26. Backup:** day 3 also captures a screen recording of the demo flow and static chart images.

## 7. Left to the builder

- Exact Streamlit page structure, styling, colours, and the animation's visual details, within §5.5.
- Exact handle-time distributions per category, and the generator's internal maths (for example Poisson arrivals).
- How the Fitness Score turns each raw metric into a 0–100 sub-score.
- How the HTML component is embedded (`components.html` with inline JSON, or a bidirectional custom component). Playback must stay client-side.
- Test granularity, beyond: every built-in algorithm, the engine's edge rules (no preemption, skill routing, ties), Excel validation, and the staffing target logic.
- Exporting results to Excel: include it only if day 3 has room.
