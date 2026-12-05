# tests/test_queue_view.py
import json, re
from engine.models import Dataset, SimSettings, DEFAULT_SLA
from engine.simulator import simulate
from algorithms.fifo import FIFO
from ui.queue_view import PLACEHOLDER, PLAYER_PATH, build_payload, render_html
from data.generator import preset_normal_2
from tests.conftest import make_ticket, make_agent

def test_payload_shape():
    r = simulate(preset_normal_2(), FIFO(DEFAULT_SLA), SimSettings())
    p = build_payload(r, DEFAULT_SLA)
    assert set(p) == {"meta", "agents", "tickets", "events"}
    assert len(p["tickets"]) == len(r.dataset.tickets) and p["events"][0]["t"] <= p["events"][-1]["t"]
    assert any(e["k"] == "QUEUE" and "q" in e for e in p["events"]) and any(e["k"] == "ABSENCE_START" for e in p["events"])

def test_render_injects_and_escapes():
    tickets = [make_ticket("</script>"), make_ticket("<!--<script>", 1)]
    r = simulate(Dataset(tickets, [make_agent()], [], {}), FIFO(DEFAULT_SLA), SimSettings())
    html = render_html(build_payload(r, DEFAULT_SLA))
    assert "/*__PAYLOAD__*/null" not in html and "\\u003c/script>" in html
    prefix, suffix = PLAYER_PATH.read_text(encoding="utf-8").split(PLACEHOLDER, 1)
    injected = html[len(prefix):len(html) - len(suffix)]
    assert "<" not in injected and "<!--" not in injected
    assert json.loads(injected)["tickets"]  # still valid JSON the player can read
    # offline (R22): nothing in the page fetches from the network
    assert not re.search(r'(src|href)\s*=\s*["\']?\s*(https?:)?//|url\(\s*["\']?\s*(https?:)?//|@import|fetch\(|XMLHttpRequest', html, re.I)

def test_empty_run_payload():
    r = simulate(Dataset([], [make_agent()], [], {}), FIFO(DEFAULT_SLA), SimSettings())
    assert build_payload(r, DEFAULT_SLA)["tickets"] == {}
