# tests/test_kaggle_import.py
import datetime as dt, pytest
from pathlib import Path
from data.kaggle_import import load_kaggle_csv, list_days, typical_day, import_day, kaggle_shifts, KAGGLE_CSV
FIX = Path("tests/fixtures/kaggle_sample.csv")

def test_import_day_maps_fields():
    ds = import_day(load_kaggle_csv(FIX), dt.date(2024, 3, 5), n_agents=3, seed=1)
    assert len(ds.tickets) == 10 and {t.source for t in ds.tickets} == {"kaggle"}
    assert ds.tickets[0].arrival_time == 0.5 and ds.tickets[-1].arrival_time == 1439.0
    assert "Critical" in {t.urgency for t in ds.tickets} and "urgent" not in {t.urgency for t in ds.tickets}
    assert len(ds.agents) == 3 and ds.config["source"] == "kaggle" and ds.config["kaggle_date"] == "2024-03-05"
    assert ds.tickets == import_day(load_kaggle_csv(FIX), dt.date(2024, 3, 5), n_agents=3, seed=1).tickets

def test_shifts_cover_day():
    assert kaggle_shifts(3) == [(0, 540), (480, 1020), (960, 1440)]
    assert kaggle_shifts(1) == [(0, 1440)]

def test_list_and_typical_day():
    df = load_kaggle_csv(FIX)
    assert list(list_days(df)["tickets"]) == [1, 10, 1] and typical_day(df) == dt.date(2024, 3, 4)

@pytest.mark.skipif(not KAGGLE_CSV.exists(), reason="Kaggle CSV not downloaded")
def test_real_csv_typical_day_size():
    df = load_kaggle_csv()
    assert 43 <= len(import_day(df, typical_day(df)).tickets) <= 95
