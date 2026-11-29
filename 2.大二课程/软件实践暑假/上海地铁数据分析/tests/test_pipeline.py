from pathlib import Path

import pandas as pd

from src.pipeline import _normalize_columns, load_and_aggregate


def test_normalize_columns_filters_invalid_rows():
    raw = pd.DataFrame({"date": [20170501, 20170501], "timeslot": [48, 200], "station": [1, 1], "inFlow": [10, -1], "outFlow": [12, 2]})
    clean = _normalize_columns(raw)
    assert len(clean) == 1
    assert clean.iloc[0].totalFlow == 22
    assert clean.iloc[0].hour == 8


def test_chunk_aggregation(tmp_path: Path):
    path = tmp_path / "flow.csv"
    pd.DataFrame({"date": [20170501, 20170501], "timeslot": [48, 49], "station": [1, 1], "inFlow": [10, 5], "outFlow": [4, 1]}).to_csv(path, index=False)
    hourly, station_hour, quality = load_and_aggregate(path, chunksize=1)
    assert hourly.iloc[0].totalFlow == 20
    assert station_hour.iloc[0].inFlow == 15
    assert quality["dropped_rows"] == 0

