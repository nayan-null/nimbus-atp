# tests/test_dashboard.py
from engine.models import Dataset, SimSettings, DEFAULT_SLA
from engine.simulator import simulate
from algorithms.fifo import FIFO
from algorithms.strict_priority import StrictPriority
from metrics.metrics import compute_metrics
from metrics.scoring import fitness_score
from metrics.staffing import SweepResult, sweep
from data.generator import preset_normal_2
from ui.dashboard import (
    fig_wait_by_urgency, fig_queue_length, fig_utilisation, fig_gantt,
    fig_compare_waits, fig_sweep, compare_table,
)

COLUMNS = ["Algorithm", "Score", "Grade", "Avg wait", "Critical avg wait", "Max Low wait",
           "SLA breach %", "Utilisation %", "Unfinished", "Avg decision ms"]


def _row(cls, ds):
    r = simulate(ds, cls(DEFAULT_SLA), SimSettings())
    m = compute_metrics(r, DEFAULT_SLA)
    score, grade, _ = fitness_score(m, DEFAULT_SLA)
    return r, {"algorithm": cls.name, "metrics": m, "score": score, "grade": grade}


def test_all_figures_on_normal_2():
    ds = preset_normal_2()
    r_fifo, row_fifo = _row(FIFO, ds)
    _, row_sp = _row(StrictPriority, ds)
    rows = [row_fifo, row_sp]
    m = row_fifo["metrics"]
    res = sweep(ds, {"FIFO": (FIFO, {}), "Strict Priority": (StrictPriority, {})}, SimSettings(), max_agents=3)
    figs = [fig_wait_by_urgency(m), fig_queue_length(r_fifo), fig_utilisation(m), fig_gantt(r_fifo),
            fig_compare_waits(rows), fig_sweep(res, 0.05)]
    for fig in figs:
        assert len(fig.data) >= 1
    assert len(figs[-1].data) >= 3 * 2
    # box plot traces follow URGENCIES order
    assert [t.name for t in figs[0].data] == ["Critical", "High", "Medium", "Low"]
    # utilisation target line at 0.85
    assert any(s.y0 == 0.85 and s.y1 == 0.85 for s in figs[2].layout.shapes)
    df = compare_table(rows)
    assert list(df.columns) == COLUMNS and len(df) == 2
    assert list(df["Score"]) == sorted(df["Score"], reverse=True)


def test_figures_on_empty_run_do_not_raise():
    r = simulate(Dataset([], [], [], {}), FIFO(DEFAULT_SLA), SimSettings())
    m = compute_metrics(r, DEFAULT_SLA)
    score, grade, _ = fitness_score(m, DEFAULT_SLA)
    rows = [{"algorithm": "FIFO", "metrics": m, "score": score, "grade": grade}]
    fig_wait_by_urgency(m); fig_queue_length(r); fig_utilisation(m); fig_gantt(r)
    fig_compare_waits(rows); fig_compare_waits([])
    fig_sweep(SweepResult([], {}, {}), 0.05)
    fig_sweep(SweepResult([{"algorithm": "X", "agents": 1, "breach_rate": 0.5, "critical_ok": False,
                            "avg_wait": 3.0, "utilisation": 0.9, "meets": False}],
                          {"X": None}, {"X": None}, {"X": "boom"}), 0.05)
    assert list(compare_table(rows).columns) == COLUMNS
    assert list(compare_table([]).columns) == COLUMNS


def test_multi_series_legends_sit_right_of_the_plot():   # final review D5
    ds = preset_normal_2()
    r, row = _row(FIFO, ds)
    for fig in (fig_gantt(r), fig_compare_waits([row])):
        assert fig.layout.legend.orientation == "v" and fig.layout.legend.x >= 1
