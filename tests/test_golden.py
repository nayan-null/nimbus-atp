import json, pytest
from pathlib import Path
from data.excel_io import load_workbook
from engine.models import SimSettings, DEFAULT_SLA   # golden runs use default settings, ignoring any Config overrides
from engine.simulator import simulate
from metrics.metrics import compute_metrics
from metrics.scoring import fitness_score
from algorithms.registry import discover_algorithms

GOLD = json.loads(Path("tests/golden/baselines.json").read_text())
ALGOS = discover_algorithms()[0]

@pytest.mark.parametrize("sample", sorted(GOLD))
def test_baselines_unchanged(sample):
    ds, rep = load_workbook(Path("data/samples") / f"{sample}.xlsx"); assert rep.ok
    for name, exp in GOLD[sample].items():
        m = compute_metrics(simulate(ds, ALGOS[name](DEFAULT_SLA), SimSettings()), DEFAULT_SLA)
        assert round(fitness_score(m, DEFAULT_SLA)[0], 3) == exp["score"], (sample, name)

def test_story_starvation():   # R23: the starvation flood separates Strict Priority from Aging
    g = GOLD["edge_starvation"]
    assert g["Strict Priority"]["max_low_wait"] > g["Priority with Aging"]["max_low_wait"]

def test_story_all_on_break():   # TC01 arrives at 120 while every agent is on break until 140
    assert GOLD["edge_all_on_break"]["FIFO"]["tc01_wait"] >= 15
