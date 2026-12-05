"""Plotly figures and the comparison table for the metrics dashboard (Task 14).

Figures are sized for a 1280x720 projector: large fonts, compact margins, and a
fixed height so Streamlit can stretch them to the container width.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from engine.event_log import QUEUE, SimResult
from engine.models import URGENCIES
from metrics.metrics import Metrics
from metrics.staffing import SweepResult
from ui.queue_view import _natural_key
from ui.themes import LIGHT, Theme, style_figure

URGENCY_COLOURS = LIGHT.urgency  # Light-theme values; figures take their colours from the theme argument
ABSENCE_COLOUR = "#bdbdbd"
UTILISATION_TARGET = 0.85
# Colour-blind-safe series colours for algorithms (Okabe-Ito), distinct from the urgency colours' role.
ALGO_COLOURS = LIGHT.algo

COMPARE_COLUMNS = [
    "Algorithm", "Score", "Grade", "Avg wait", "Critical avg wait", "Max Low wait",
    "SLA breach %", "Utilisation %", "Unfinished", "Avg decision ms",
]


def _layout(fig: go.Figure, title: str, height: int = 360, theme: Theme = LIGHT, **kwargs) -> go.Figure:
    style_figure(fig, theme)
    fig.update_layout(
        title={"text": title, "x": 0.01, "font": {"size": 18}},
        font={"size": 14},
        height=height,
        margin={"l": 60, "r": 20, "t": 50, "b": 45},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
        **kwargs,
    )
    return fig


def _side_legend(fig: go.Figure) -> go.Figure:
    """Vertical legend right of the plot, so it never covers the title or subplot titles (D5)."""
    fig.update_layout(
        legend={"orientation": "v", "yanchor": "top", "y": 1, "xanchor": "left", "x": 1.02},
        margin={"r": 40},  # plotly widens this further to fit the legend text
    )
    return fig


def _no_data(fig: go.Figure, theme: Theme = LIGHT) -> go.Figure:
    fig.add_annotation(text="No data", showarrow=False, xref="paper", yref="paper",
                       x=0.5, y=0.5, font={"size": 18, "color": theme.muted})
    return fig


def _algo_colour(i: int, theme: Theme = LIGHT) -> str:
    return theme.algo[i % len(theme.algo)]


def fig_wait_by_urgency(m: Metrics, theme: Theme = LIGHT) -> go.Figure:
    """Box plot of per-ticket waits by urgency, in URGENCIES order."""
    fig = go.Figure()
    per_ticket = m.per_ticket or []
    for u in URGENCIES:
        waits = [r["wait"] for r in per_ticket if r.get("urgency") == u and r.get("wait") is not None]
        fig.add_trace(go.Box(y=waits, name=u, marker_color=theme.urgency[u],
                             boxmean=True, showlegend=False))
    _layout(fig, "Wait by urgency", theme=theme, yaxis_title="Wait (min)")
    if not per_ticket:
        _no_data(fig, theme)
    return fig


def fig_queue_length(result: SimResult, theme: Theme = LIGHT) -> go.Figure:
    """Step line of queue length over time, from an empty queue at t=0."""
    xs, ys = [0.0], [0]
    for ev in result.events or []:
        if ev.kind == QUEUE:
            xs.append(ev.time)
            ys.append(len(ev.queue or []))
    end = result.end_time or 0.0
    if end > xs[-1]:
        xs.append(end)
        ys.append(ys[-1])
    fig = go.Figure(go.Scatter(x=xs, y=ys, mode="lines", line={"shape": "hv", "width": 2, "color": theme.blue},
                               fill="tozeroy", name="Queue length",
                               hovertemplate="t=%{x:.1f} min<br>%{y} waiting<extra></extra>"))
    _layout(fig, "Queue length over time", theme=theme, xaxis_title="Time (min)", yaxis_title="Tickets waiting")
    fig.update_yaxes(rangemode="tozero")
    if len(xs) <= 1:
        _no_data(fig, theme)
    return fig


def fig_utilisation(m: Metrics, theme: Theme = LIGHT) -> go.Figure:
    """One bar per agent, with a dashed target line at 0.85."""
    by_agent = m.utilisation_by_agent or {}
    agents = sorted(by_agent, key=_natural_key)
    fig = go.Figure(go.Bar(x=agents, y=[by_agent[a] for a in agents], marker_color=theme.blue,
                           name="Utilisation", hovertemplate="%{x}: %{y:.0%}<extra></extra>"))
    fig.add_shape(type="line", xref="paper", x0=0, x1=1, yref="y",
                  y0=UTILISATION_TARGET, y1=UTILISATION_TARGET, line={"dash": "dash", "color": theme.red, "width": 2})
    fig.add_annotation(text="85% target", xref="paper", x=1, y=UTILISATION_TARGET, yref="y",
                       xanchor="right", yanchor="bottom", showarrow=False, font={"color": theme.red})
    _layout(fig, "Utilisation by agent", theme=theme, yaxis_title="Utilisation")
    fig.update_yaxes(tickformat=".0%", range=[0, max(1.0, max(by_agent.values(), default=0.0)) * 1.05])
    if not agents:
        _no_data(fig, theme)
    return fig


def fig_gantt(result: SimResult, theme: Theme = LIGHT) -> go.Figure:
    """Timeline per agent: busy bars coloured by ticket urgency, absence bars grey and hatched."""
    urgency_of = {t.ticket_id: t.urgency for t in result.dataset.tickets}
    busy = result.busy or {}
    absences = result.absences or {}
    agents = sorted(
        set(a.agent_id for a in result.dataset.agents) | set(busy) | set(absences), key=_natural_key
    )
    fig = go.Figure()
    for u in URGENCIES:
        bars = [(aid, s, e, tid) for aid in agents for s, e, tid in busy.get(aid, []) if urgency_of.get(tid) == u]
        if not bars:
            continue
        fig.add_trace(go.Bar(
            orientation="h", name=u, marker_color=theme.urgency[u],
            y=[b[0] for b in bars], base=[b[1] for b in bars], x=[b[2] - b[1] for b in bars],
            customdata=[[b[3], b[1], b[2]] for b in bars],
            hovertemplate="%{y} - %{customdata[0]}<br>%{customdata[1]:.1f} to %{customdata[2]:.1f} min<extra></extra>",
        ))
    away = [(aid, s, e, d) for aid in agents for s, e, d in absences.get(aid, [])]
    if away:
        fig.add_trace(go.Bar(
            orientation="h", name="Away", marker={"color": ABSENCE_COLOUR if not theme.is_dark else theme.muted, "pattern": {"shape": "/"}},
            y=[a[0] for a in away], base=[a[1] for a in away], x=[a[2] - a[1] for a in away],
            customdata=[[a[3] or "away", a[1], a[2]] for a in away],
            hovertemplate="%{y} - %{customdata[0]}<br>%{customdata[1]:.1f} to %{customdata[2]:.1f} min<extra></extra>",
        ))
    height = max(300, min(640, 90 + 32 * len(agents)))
    _layout(fig, "Agent timeline", height=height, theme=theme, barmode="overlay", xaxis_title="Time (min)")
    _side_legend(fig)
    fig.update_yaxes(categoryorder="array", categoryarray=list(reversed(agents)), type="category")
    if not fig.data:
        _no_data(fig, theme)
    return fig


def fig_compare_waits(rows: list, theme: Theme = LIGHT) -> go.Figure:
    """Grouped bars of average wait by urgency, one trace per algorithm."""
    fig = go.Figure()
    for i, row in enumerate(rows or []):
        wbu = row["metrics"].wait_by_urgency or {}
        fig.add_trace(go.Bar(
            x=list(URGENCIES), y=[(wbu.get(u) or {}).get("avg", 0.0) for u in URGENCIES],
            name=str(row["algorithm"]), marker_color=_algo_colour(i, theme),
            hovertemplate="%{x}: %{y:.1f} min<extra>" + str(row["algorithm"]) + "</extra>",
        ))
    _layout(fig, "Average wait by urgency", theme=theme, barmode="group", yaxis_title="Avg wait (min)")
    _side_legend(fig)
    if not fig.data:
        _no_data(fig, theme)
    return fig


def fig_sweep(res: SweepResult, max_breach: float, theme: Theme = LIGHT) -> go.Figure:
    """Breach rate, average wait and utilisation against agent count, one trace per algorithm per row."""
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06,
                        subplot_titles=("SLA breach rate", "Average wait (min)", "Utilisation"))
    rows = res.rows or []
    names = list(dict.fromkeys([r["algorithm"] for r in rows] + list(res.min_agents or {})))
    for i, name in enumerate(names):
        colour = _algo_colour(i, theme)
        algo_rows = sorted((r for r in rows if r["algorithm"] == name), key=lambda r: r["agents"])
        ks = [r["agents"] for r in algo_rows]
        for row_no, key in ((1, "breach_rate"), (2, "avg_wait"), (3, "utilisation")):
            fig.add_trace(go.Scatter(
                x=ks, y=[r[key] for r in algo_rows], mode="lines+markers", name=str(name),
                legendgroup=str(name), showlegend=row_no == 1, line={"color": colour, "width": 2},
            ), row=row_no, col=1)
        k_min = (res.min_agents or {}).get(name)
        hit = [r for r in algo_rows if r["agents"] == k_min]
        if k_min is not None and hit:
            fig.add_trace(go.Scatter(
                x=[k_min], y=[hit[0]["breach_rate"]], mode="markers", legendgroup=str(name), showlegend=False,
                marker={"symbol": "star", "size": 16, "color": colour, "line": {"color": theme.ink, "width": 1}},
                name=f"{name}: min {k_min} agents",
                hovertemplate=f"{name}: target met with {k_min} agents<extra></extra>",
            ), row=1, col=1)
    fig.add_shape(type="line", xref="x domain", x0=0, x1=1, yref="y", y0=max_breach, y1=max_breach,
                  line={"dash": "dash", "color": theme.red, "width": 2})
    _layout(fig, "Staffing sweep", height=620, theme=theme)
    _side_legend(fig)
    fig.update_xaxes(title_text="Agents", dtick=1, row=3, col=1)
    fig.update_yaxes(tickformat=".0%", row=1, col=1)
    fig.update_yaxes(tickformat=".0%", row=3, col=1)
    if not rows:
        _no_data(fig, theme)
    return fig


def compare_table(rows: list) -> pd.DataFrame:
    """One row per algorithm, sorted by score descending."""
    records = []
    for row in rows or []:
        m = row["metrics"]
        crit = (m.wait_by_urgency or {}).get("Critical") or {}
        records.append({
            "Algorithm": row["algorithm"],
            "Score": round(float(row["score"]), 1),
            "Grade": row["grade"],
            "Avg wait": round(m.avg_wait, 1),
            "Critical avg wait": round(crit.get("avg", 0.0), 1),
            "Max Low wait": round(m.max_low_wait, 1),
            "SLA breach %": round(m.breach_rate * 100.0, 1),
            "Utilisation %": round(m.utilisation * 100.0, 1),
            "Unfinished": m.unfinished,
            "Avg decision ms": round(m.avg_decision_ms, 3),
        })
    df = pd.DataFrame(records, columns=COMPARE_COLUMNS)
    return df.sort_values("Score", ascending=False, kind="mergesort").reset_index(drop=True)
