"""Colour themes: one palette drives the Streamlit app, the Plotly charts and the queue player.

Light is Streamlit's own default look. The dark themes follow the published palettes of
Tokyo Night (enkia), Night Owl (Sarah Drasner) and SynthWave '84 (Robb Owen).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import plotly.graph_objects as go


@dataclass(frozen=True)
class Theme:
    name: str
    slug: str            # used in the ?theme= URL parameter
    base: str            # "light" or "dark"
    bg: str              # page background
    panel: str           # cards, inputs, secondary background
    sidebar: str
    ink: str             # body text
    muted: str           # captions, axis labels
    line: str            # borders and grid lines
    accent: str          # primary buttons, links, progress
    red: str             # Critical, alerts, target lines
    orange: str          # High
    blue: str            # Medium, single-series charts
    low: str             # Low
    green: str           # done / OK
    yellow: str          # breaks / warnings
    violet: str
    card_ink: str        # text on urgency-coloured ticket cards
    algo: Tuple[str, ...]  # one colour per algorithm series

    @property
    def urgency(self) -> Dict[str, str]:
        return {"Critical": self.red, "High": self.orange, "Medium": self.blue, "Low": self.low}

    @property
    def is_dark(self) -> bool:
        return self.base == "dark"


LIGHT = Theme(
    name="Light", slug="light", base="light",
    bg="#ffffff", panel="#f0f2f6", sidebar="#f0f2f6", ink="#31333f", muted="#7f7f7f", line="#dde2ea",
    accent="#2563eb", red="#d62728", orange="#ff7f0e", blue="#1f77b4", low="#7f7f7f",
    green="#2ca02c", yellow="#e6a100", violet="#9467bd", card_ink="#ffffff",
    # Okabe-Ito, colour-blind safe.
    algo=("#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00", "#F0E442", "#000000"),
)

TOKYO_NIGHT = Theme(
    name="Tokyo Night", slug="tokyo-night", base="dark",
    bg="#1a1b26", panel="#24283b", sidebar="#16161e", ink="#c0caf5", muted="#868bb0", line="#3b4261",
    accent="#7aa2f7", red="#f7768e", orange="#ff9e64", blue="#7aa2f7", low="#a9b1d6",
    green="#9ece6a", yellow="#e0af68", violet="#bb9af7", card_ink="#1a1b26",
    algo=("#7aa2f7", "#ff9e64", "#9ece6a", "#bb9af7", "#7dcfff", "#f7768e", "#e0af68", "#73daca"),
)

NIGHT_OWL = Theme(
    name="Night Owl", slug="night-owl", base="dark",
    bg="#011627", panel="#0b2942", sidebar="#01111d", ink="#d6deeb", muted="#7e97ac", line="#1d3b53",
    accent="#82aaff", red="#ef5350", orange="#f78c6c", blue="#82aaff", low="#a1b2c3",
    green="#addb67", yellow="#ecc48d", violet="#c792ea", card_ink="#011627",
    algo=("#82aaff", "#f78c6c", "#addb67", "#c792ea", "#7fdbca", "#ef5350", "#ecc48d", "#d6deeb"),
)

SYNTHWAVE_84 = Theme(
    name="SynthWave '84", slug="synthwave-84", base="dark",
    bg="#262335", panel="#34294f", sidebar="#1e1a2e", ink="#f0eff1", muted="#848bbd", line="#495495",
    accent="#ff7edb", red="#fe4450", orange="#ff8b39", blue="#36f9f6", low="#b6b1d6",
    green="#72f1b8", yellow="#fede5d", violet="#b893ce", card_ink="#241b2f",
    algo=("#36f9f6", "#ff8b39", "#72f1b8", "#ff7edb", "#fede5d", "#fe4450", "#b893ce", "#f0eff1"),
)

THEMES: Dict[str, Theme] = {t.name: t for t in (LIGHT, TOKYO_NIGHT, NIGHT_OWL, SYNTHWAVE_84)}
DEFAULT_THEME = LIGHT.name


def get_theme(name: Optional[str]) -> Theme:
    """Theme by display name or slug; anything unknown falls back to Light."""
    if name in THEMES:
        return THEMES[name]
    for t in THEMES.values():
        if t.slug == name:
            return t
    return LIGHT


def rgba(hex_colour: str, alpha: float) -> str:
    h = hex_colour.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


# --------------------------------------------------------------------------- Streamlit


def streamlit_options(theme: Theme) -> Dict[str, Optional[str]]:
    """`theme.*` config options for Streamlit.

    Light sets only `base` and resets every colour to Streamlit's default. `base` must stay set:
    with no theme option at all Streamlit sends no theme, and the browser keeps the last one.
    """
    keys = ("base", "primaryColor", "backgroundColor", "secondaryBackgroundColor", "textColor",
            "linkColor", "borderColor", "redColor", "orangeColor", "yellowColor", "greenColor",
            "blueColor", "violetColor", "sidebar.backgroundColor", "chartCategoricalColors")
    if not theme.is_dark:
        return {f"theme.{k}": ("light" if k == "base" else None) for k in keys}
    values = (theme.base, theme.accent, theme.bg, theme.panel, theme.ink, theme.accent, theme.line,
              theme.red, theme.orange, theme.yellow, theme.green, theme.blue, theme.violet,
              theme.sidebar, list(theme.algo))
    return {f"theme.{k}": v for k, v in zip(keys, values)}


# --------------------------------------------------------------------------- Plotly


def style_figure(fig: go.Figure, theme: Theme) -> go.Figure:
    """Background, text and grid colours for a figure; trace colours are set by each figure."""
    if not theme.is_dark:
        fig.update_layout(template="plotly_white")
        return fig
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=theme.bg, plot_bgcolor=theme.bg,
        font={"color": theme.ink}, title_font_color=theme.ink, legend_font_color=theme.ink,
        hoverlabel={"bgcolor": theme.panel, "bordercolor": theme.line, "font": {"color": theme.ink}},
    )
    fig.update_xaxes(gridcolor=theme.line, zerolinecolor=theme.line, linecolor=theme.line, color=theme.muted)
    fig.update_yaxes(gridcolor=theme.line, zerolinecolor=theme.line, linecolor=theme.line, color=theme.muted)
    fig.update_annotations(font_color=theme.ink, selector=lambda a: a.font.color is None)  # subplot titles
    return fig


# --------------------------------------------------------------------------- queue player


def player_css(theme: Theme) -> str:
    """A <style> block overriding the player's CSS variables; empty for Light (the built-in look)."""
    if not theme.is_dark:
        return ""
    t = theme
    css_vars = {
        "--bg": t.bg, "--panel": t.panel, "--line": t.line, "--ink": t.ink, "--muted": t.muted,
        "--accent": t.accent, "--accent-hover": t.accent,
        "--crit": t.red, "--high": t.orange, "--med": t.blue, "--low": t.low, "--ok": t.green, "--brk": t.yellow,
        "--card-ink": t.card_ink, "--desk": t.bg, "--chip": rgba(t.ink, 0.06), "--slot": t.line,
        "--track": rgba(t.ink, 0.12), "--btn": rgba(t.ink, 0.06), "--btn-hover": rgba(t.ink, 0.14),
        "--busy-line": t.accent, "--busy-bg": rgba(t.accent, 0.10),
        "--brk-line": t.yellow, "--brk-a": rgba(t.yellow, 0.06), "--brk-b": rgba(t.yellow, 0.14),
        "--off-bg": rgba(t.ink, 0.04),
        "--pill-idle-bg": rgba(t.green, 0.18), "--pill-idle": t.green,
        "--pill-busy-bg": rgba(t.accent, 0.20), "--pill-busy": t.accent,
        "--pill-brk-bg": rgba(t.yellow, 0.20), "--pill-brk": t.yellow,
        "--pill-off-bg": rgba(t.ink, 0.10), "--pill-off": t.muted,
        "--tip-bg": t.panel, "--tip-ink": t.ink, "--tip-key": t.muted,
        "--banner-bg": rgba(t.red, 0.16), "--banner-ink": t.red, "--banner-line": rgba(t.red, 0.5),
        "--more-bg": t.panel, "--more-line": t.muted, "--breach-ring": t.bg,
    }
    body = " ".join(f"{k}: {v};" for k, v in css_vars.items())
    return f"<style id=\"theme\">:root {{ {body} color-scheme: dark; }}</style>"
