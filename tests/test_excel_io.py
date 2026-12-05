# tests/test_excel_io.py
import datetime as dt, pandas as pd, pytest
from data.excel_io import parse_time, save_workbook, load_workbook
from data.generator import generate, GenParams, preset_normal_2

def test_round_trip(tmp_path):
    ds = preset_normal_2(); p = tmp_path / "w.xlsx"
    save_workbook(ds, p); back, rep = load_workbook(p)
    assert rep.ok and back.tickets == ds.tickets and back.agents == ds.agents and back.events == ds.events
    assert back.config["preset"] == ds.config["preset"]
    assert back.tickets[0].description == "" and back.tickets[0].source == "generated"

def test_settings_round_trip(tmp_path):   # R16
    from engine.models import DEFAULT_SLA
    w = {"critical_response": 0.30, "sla_compliance": 0.25, "starvation": 0.15, "fairness": 0.10, "throughput": 0.10, "utilisation": 0.10}
    s = {"sla": dict(DEFAULT_SLA, Critical=20), "skill_routing": False, "weights": w, "max_breach": 0.1}
    p = tmp_path / "s.xlsx"; save_workbook(preset_normal_2(), p, settings=s)
    back, rep = load_workbook(p)
    assert rep.ok and all(back.config[k] == v for k, v in s.items()) and back.config["skill_routing"] is False
    assert back.config["preset"] == "Normal 2 — with breaks"

def test_parse_time_forms():   # Review Focus 1
    assert parse_time(90) == 90 and parse_time("01:30") == 90 and parse_time(dt.time(1, 30)) == 90
    assert parse_time(dt.datetime(2026, 1, 1, 9, 30)) == 570 and parse_time("12.5") == 12.5
    assert parse_time(dt.timedelta(hours=25)) == 1500
    with pytest.raises(ValueError): parse_time(float("nan"))

def write(p, tickets, agents=None, events=None):
    with pd.ExcelWriter(p) as w:
        pd.DataFrame(tickets).to_excel(w, sheet_name="Tickets", index=False)
        if agents is not None: pd.DataFrame(agents).to_excel(w, sheet_name="Agents", index=False)
        if events is not None: pd.DataFrame(events).to_excel(w, sheet_name="AgentEvents", index=False)

T = dict(ticket_id="T1", arrival_time="09:30", urgency=" critical ", category="BUG", handle_time=10)
A = dict(agent_id="A1", name="Ann", skills="bug, how_to", shift_start=0, shift_end=600)

def test_hand_edited_normalised(tmp_path):
    p = tmp_path / "h.xlsx"; write(p, [T], [A])
    ds, rep = load_workbook(p)
    assert rep.ok and ds.tickets[0].urgency == "Critical" and ds.tickets[0].category == "bug"
    assert ds.tickets[0].arrival_time == 570 and ds.events == [] and ds.agents[0].skills == frozenset({"bug", "how_to"})

def test_errors_collected_not_raised(tmp_path):
    p = tmp_path / "bad.xlsx"
    write(p, [T, dict(T, urgency="Urgentish"), dict(T, category="cooking", ticket_id="T2"), dict(T, ticket_id="T3", arrival_time=-1),
              dict(T, ticket_id="T4", handle_time=None)],
          [A], [dict(agent_id="ZZ", event_type="break", start_time=10, end_time=20),
                dict(agent_id="A1", event_type="break", start_time=30, end_time=None)])
    ds, rep = load_workbook(p)
    assert ds is None
    text = " ".join(rep.errors).lower()
    for needle in ["duplicate", "urgentish", "cooking", "negative", "zz", "missing"]:
        assert needle in text

def test_missing_sheet_or_column(tmp_path):
    p = tmp_path / "m.xlsx"; write(p, [{k: v for k, v in T.items() if k != "handle_time"}])
    ds, rep = load_workbook(p)
    assert ds is None and any("handle_time" in e for e in rep.errors) and any("agents" in e.lower() for e in rep.errors)

def test_warnings_for_overlap_and_outside_shift(tmp_path):
    p = tmp_path / "w.xlsx"
    write(p, [dict(T, ticket_id="T9")], [A], [dict(agent_id="A1", event_type="break", start_time=10, end_time=30),
                                       dict(agent_id="A1", event_type="break", start_time=20, end_time=40),
                                       dict(agent_id="A1", event_type="break", start_time=590, end_time=620)])
    ds, rep = load_workbook(p)
    assert rep.ok and len(rep.warnings) >= 2
