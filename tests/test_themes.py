# tests/test_themes.py
import re
from pathlib import Path

import pytest

from data.generator import preset_normal_2
from engine.models import DEFAULT_SLA, SimSettings
from engine.simulator import simulate
from algorithms.fifo import FIFO
from metrics.metrics import compute_metrics
from ui.dashboard import fig_gantt, fig_utilisation, fig_wait_by_urgency
from ui.queue_view import PLAYER_PATH, apply_player_theme, build_payload, render_html
from ui.themes import LIGHT, NIGHT_OWL, SYNTHWAVE_84, THEMES, TOKYO_NIGHT, get_theme, player_css, streamlit_options

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
DARK = [TOKYO_NIGHT, NIGHT_OWL, SYNTHWAVE_84]


def _contrast(a: str, b: str) -> float:
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted([lum(a), lum(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_theme_list_and_lookup():
    assert list(THEMES) == ["Light", "Tokyo Night", "Night Owl", "SynthWave '84"]
    assert get_theme("Night Owl") is NIGHT_OWL
    assert get_theme("synthwave-84") is SYNTHWAVE_84       # slug, as in ?theme=
    assert get_theme("nope") is LIGHT and get_theme(None) is LIGHT


@pytest.mark.parametrize("theme", list(THEMES.values()), ids=lambda t: t.slug)
def test_palette_is_complete_hex(theme):
    for field in ("bg", "panel", "sidebar", "ink", "muted", "line", "accent", "red", "orange", "blue",
                  "low", "green", "yellow", "violet", "card_ink"):
        assert HEX.match(getattr(theme, field)), field
    assert len(theme.algo) == 8 and all(HEX.match(c) for c in theme.algo)
    assert set(theme.urgency) == {"Critical", "High", "Medium", "Low"}


@pytest.mark.parametrize("theme", DARK, ids=lambda t: t.slug)
def test_dark_themes_are_readable(theme):
    assert _contrast(theme.ink, theme.bg) >= 7
    assert _contrast(theme.ink, theme.panel) >= 7
    assert _contrast(theme.muted, theme.bg) >= 4.5
    for colour in theme.urgency.values():          # ticket-card text on each urgency colour
        assert _contrast(theme.card_ink, colour) >= 4.5


def test_streamlit_options():
    light = streamlit_options(LIGHT)
    assert light["theme.base"] == "light"          # never all-None: the browser would keep a dark theme
    assert all(v is None for k, v in light.items() if k != "theme.base")   # colours = Streamlit default
    opts = streamlit_options(TOKYO_NIGHT)
    assert opts["theme.base"] == "dark" and opts["theme.backgroundColor"] == "#1a1b26"
    assert opts["theme.chartCategoricalColors"] == list(TOKYO_NIGHT.algo)
    assert set(opts) == set(streamlit_options(LIGHT))   # switching back resets every option set


def test_player_theme_injection():
    html = render_html(build_payload(simulate(preset_normal_2(), FIFO(DEFAULT_SLA), SimSettings()), DEFAULT_SLA))
    assert apply_player_theme(html, LIGHT) == html and apply_player_theme(html, None) == html
    themed = apply_player_theme(html, SYNTHWAVE_84)
    assert themed.count('<style id="theme">') == 1
    assert themed.index('<style id="theme">') < themed.index("</head>")
    assert "--bg: #262335;" in player_css(SYNTHWAVE_84)


def test_player_css_uses_variables_only():
    """Every colour in the player's stylesheet comes from a :root variable, so themes cover it all."""
    src = PLAYER_PATH.read_text(encoding="utf-8")
    style = src[src.index("<style>"):src.index("</style>")]
    rules = style[style.index("}", style.index(":root")) + 1:]   # everything after the :root block
    leftovers = re.findall(r"#[0-9a-fA-F]{3,6}\b", rules)
    assert not leftovers, leftovers
    assert not re.findall(r'style="background:#', src)          # legend swatches too


def test_figures_follow_theme():
    r = simulate(preset_normal_2(), FIFO(DEFAULT_SLA), SimSettings())
    m = compute_metrics(r, DEFAULT_SLA)
    fig = fig_wait_by_urgency(m, NIGHT_OWL)
    assert fig.layout.paper_bgcolor == NIGHT_OWL.bg and fig.layout.plot_bgcolor == NIGHT_OWL.bg
    assert [t.marker.color for t in fig.data] == [NIGHT_OWL.urgency[u] for u in ("Critical", "High", "Medium", "Low")]
    util = fig_utilisation(m, TOKYO_NIGHT)
    assert util.data[0].marker.color == TOKYO_NIGHT.blue
    assert util.layout.annotations[0].font.color == TOKYO_NIGHT.red     # target label keeps its colour
    assert fig_gantt(r).layout.template.layout.paper_bgcolor == "white"  # default stays Light
