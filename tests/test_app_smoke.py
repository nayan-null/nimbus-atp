from pathlib import Path

from streamlit.testing.v1 import AppTest

# AppTest.from_file resolves a relative path against this test file, not the cwd.
APP = str(Path(__file__).resolve().parent.parent / "app.py")


def test_app_loads_preset_and_runs():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    at.selectbox(key="preset_pick").select("Normal 1 — steady load").run()
    at.button(key="load_preset").click().run()
    at.button(key="run_sim").click().run()
    assert not at.exception and at.session_state["last_run"]["grade"] in ("A", "B", "C", "D", "F")
    # The three Simulate metric tables, identified by their distinctive columns.
    columns = [set(df.value.columns) for df in at.dataframe]
    assert any({"Avg turnaround", "Throughput / h", "Never started"} <= c for c in columns)   # performance
    per_urgency = [df.value for df in at.dataframe if "Jain fairness" in df.value.columns]
    assert per_urgency and list(per_urgency[0]["Urgency"]) == ["Critical", "High", "Medium", "Low"]
    assert any({"Max Low wait", "Tickets over 240 min", "Avg decision ms"} <= c for c in columns)  # fitness
    at.button(key="run_compare").click().run()
    assert len(at.session_state["compare_rows"]) >= 5
    at.slider(key="max_agents").set_value(3).run()
    at.button(key="run_sweep").click().run()
    assert not at.exception and 0 < at.session_state["settings"]["max_breach"] < 1
    assert not at.error                    # tab guards turn exceptions into st.error; none expected


class _BrokenInit:
    name = "Broken init"
    description = ""
    params = []

    def __init__(self, sla, **params):
        raise RuntimeError("constructor exploded")


def test_failed_algorithms_are_reported_not_compared():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.button(key="load_preset").click().run()
    good = dict(at.session_state["algos"])
    at.session_state["algos"] = {**good, _BrokenInit.name: _BrokenInit}
    at.run()
    at.button(key="run_compare").click().run()
    assert not at.exception
    names = [r["algorithm"] for r in at.session_state["compare_rows"]]
    assert _BrokenInit.name not in names and len(names) == len(good)
    assert "constructor exploded" in at.session_state["compare_errors"][_BrokenInit.name]
    at.slider(key="max_agents").set_value(2).run()
    at.button(key="run_sweep").click().run()
    assert not at.exception
    errors = [e.value for e in at.error]
    assert any("Broken init failed" in e and "constructor exploded" in e for e in errors)
    assert not any(m.value.startswith(_BrokenInit.name) for m in at.markdown)


def test_theme_switch_sets_streamlit_config_and_back():
    from streamlit import config

    try:
        at = AppTest.from_file(APP, default_timeout=60).run()
        assert at.selectbox(key="sb_theme").value == "Light"
        at.selectbox(key="sb_theme").select("Tokyo Night").run()
        assert not at.exception
        assert config.get_option("theme.base") == "dark"
        assert config.get_option("theme.backgroundColor") == "#1a1b26"
        assert at.query_params["theme"] == ["tokyo-night"]
        at.selectbox(key="sb_theme").select("Light").run()
        assert not at.exception and config.get_option("theme.backgroundColor") is None
        assert config.get_option("theme.base") == "light"
    finally:  # the config is process-wide: never leak a dark theme into other tests
        from ui.themes import LIGHT, streamlit_options

        for key, value in streamlit_options(LIGHT).items():
            config.set_option(key, value)


def test_button_click_survives_a_theme_set_by_another_tab():
    """Regression: a session whose theme differs from the server config must not rerun
    before handling a click (two tabs on different themes swallowed every Load click)."""
    from streamlit import config
    from ui.themes import LIGHT, NIGHT_OWL, streamlit_options

    try:
        at = AppTest.from_file(APP, default_timeout=60).run()
        at.selectbox(key="sb_theme").select("SynthWave '84").run()
        for key, value in streamlit_options(NIGHT_OWL).items():   # "another tab" picks Night Owl
            config.set_option(key, value)
        at.button(key="load_sample_0").click().run()
        assert not at.exception
        assert at.session_state["dataset_label"].startswith("Sample: ")
        assert at.session_state["sb_theme"] == "Night Owl"         # follows the shared theme
    finally:
        for key, value in streamlit_options(LIGHT).items():
            config.set_option(key, value)
