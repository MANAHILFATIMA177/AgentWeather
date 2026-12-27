import pandas as pd

from src.cleaning import clean
from src.features import TARGETS, add_targets
from src.fetch_live import resolve_aqi


def test_model_aqi_is_used_when_station_is_missing():
    record = resolve_aqi({"aqi": None, "model_aqi": 90})
    assert record["aqi"] == 90 and record["aqi_source"] == "model"


def test_missing_hour_is_filled_from_the_past():
    frame = pd.DataFrame({"timestamp": ["2026-01-01 00:00", "2026-01-01 02:00"], "aqi": [50, 70]})
    result = clean(frame)
    assert result["aqi"].tolist() == [50, 50, 70]
    assert result["imputed"].tolist() == [0, 1, 0]


def test_target_is_24_hours_ahead():
    frame = pd.DataFrame({name: range(30) for name in TARGETS})
    result = add_targets(frame)
    assert result["target_aqi"].iloc[0] == 24
    assert result["target_aqi"].isna().sum() == 24
    assert result["target_rain"].isna().sum() == 24
