"""Rebuild the demo workbooks in data/samples/ and the golden results in tests/golden/baselines.json.

Safe to re-run: every file is overwritten from the presets (and the Kaggle CSV, when present).
Run from the project root: `.venv/bin/python -m scripts.build_samples`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from algorithms.registry import discover_algorithms  # noqa: E402
from data import generator  # noqa: E402
from data.excel_io import load_workbook, save_workbook  # noqa: E402
from data.kaggle_import import KAGGLE_CSV, import_day, load_kaggle_csv, typical_day  # noqa: E402
from engine.models import DEFAULT_SLA, SimSettings  # noqa: E402
from engine.simulator import simulate  # noqa: E402
from metrics.metrics import compute_metrics  # noqa: E402
from metrics.scoring import fitness_score  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SAMPLES_DIR = ROOT / "data" / "samples"
BASELINES = ROOT / "tests" / "golden" / "baselines.json"
BUILTINS = ("FIFO", "Strict Priority", "Priority with Aging", "SLA / Earliest Deadline First", "Shortest Job First")

# Sample file name -> preset builder in data/generator.py.
SAMPLE_PRESETS = {
    "normal_1": generator.preset_normal_1,
    "normal_2": generator.preset_normal_2,
    "edge_all_on_break": generator.preset_edge_all_on_break,
    "edge_critical_burst": generator.preset_edge_critical_burst,
    "edge_starvation": generator.preset_edge_starvation,
    "edge_no_skill": generator.preset_edge_no_skill,
    "edge_quiet": generator.preset_edge_quiet,
}


def save_samples() -> list:
    """Write every sample workbook; return the sample names written."""
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    names = []
    for name, build in SAMPLE_PRESETS.items():
        save_workbook(build(), SAMPLES_DIR / f"{name}.xlsx")
        names.append(name)
    csv = ROOT / KAGGLE_CSV
    if csv.exists():
        df = load_kaggle_csv(csv)
        save_workbook(import_day(df, typical_day(df), n_agents=3, seed=0), SAMPLES_DIR / "kaggle_typical_day.xlsx")
        names.append("kaggle_typical_day")
    return names


def _r(x) -> float:
    return round(float(x), 3)


def baseline_row(ds, cls) -> dict:
    """Golden numbers for one algorithm on one dataset, under default settings and SLA."""
    m = compute_metrics(simulate(ds, cls(DEFAULT_SLA), SimSettings()), DEFAULT_SLA)
    score = fitness_score(m, DEFAULT_SLA)[0]
    tc01 = next((row["wait"] for row in m.per_ticket if row["ticket_id"] == "TC01"), None)
    return {
        "score": _r(score),
        "breach_rate": _r(m.breach_rate),
        "max_low_wait": _r(m.max_low_wait),
        "critical_avg_wait": _r(m.wait_by_urgency.get("Critical", {}).get("avg", 0.0)),
        "tc01_wait": None if tc01 is None else _r(tc01),
    }


def build_baselines(names: list) -> dict:
    """Run the five built-ins on each saved workbook (reloaded, exactly as the golden test does)."""
    algos = discover_algorithms(ROOT / "algorithms")[0]
    gold = {}
    for name in names:
        ds, rep = load_workbook(SAMPLES_DIR / f"{name}.xlsx")
        if not rep.ok:
            raise RuntimeError(f"{name}.xlsx failed validation: {rep.errors}")
        gold[name] = {algo: baseline_row(ds, algos[algo]) for algo in BUILTINS}
    return gold


def main() -> None:
    names = save_samples()
    gold = build_baselines(names)
    BASELINES.parent.mkdir(parents=True, exist_ok=True)
    BASELINES.write_text(json.dumps(gold, indent=2, sort_keys=True) + "\n")
    print(f"Wrote {len(names)} workbooks to {SAMPLES_DIR} and baselines for {len(gold)} samples to {BASELINES}")


if __name__ == "__main__":
    main()
