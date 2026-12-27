from src import aqicn, openweather
from src.backfill import to_frame
from src.fetch_live import build_record


def test_openweather_without_rain_is_zero():
    data = {"main": {"temp": 12.5, "humidity": 60}, "wind": {"speed": 2.0, "deg": 90}}
    assert openweather.parse_weather(data)["precipitation"] == 0.0


def test_aqicn_missing_reading():
    assert aqicn.parse({"status": "ok", "data": {"aqi": "-"}})["aqi"] is None


def test_one_source_failing_keeps_the_other():
    def broken():
        raise RuntimeError("down")

    record = build_record({"a": broken, "b": lambda: {"aqi": 80}})
    assert record["a_ok"] is False and record["aqi"] == 80


def test_history_columns_are_renamed():
    data = {"hourly": {"time": ["2026-01-01T00:00"], "us_aqi": [100]}}
    assert list(to_frame(data, {"us_aqi": "aqi"}).columns) == ["timestamp", "aqi"]
