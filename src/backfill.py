"""Download hourly history from Open-Meteo and save it as CSV."""
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from src.config import BACKFILL_START, LAT, LON
from src.http import get_json

WEATHER_URL = "https://archive-api.open-meteo.com/v1/archive"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

WEATHER_COLUMNS = {
    "temperature_2m": "temperature",
    "relative_humidity_2m": "humidity",
    "precipitation": "precipitation",
    "wind_speed_10m": "wind_speed",
    "wind_direction_10m": "wind_direction",
}
AIR_COLUMNS = {
    "us_aqi": "aqi",
    "uv_index": "uv_index",
    "pm2_5": "pm2_5",
    "pm10": "pm10",
    "ozone": "o3",
    "nitrogen_dioxide": "no2",
}


def to_frame(data: dict, columns: dict) -> pd.DataFrame:
    frame = pd.DataFrame(data["hourly"]).rename(columns={"time": "timestamp", **columns})
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    return frame


def download(url: str, columns: dict, start: str, end: str) -> pd.DataFrame:
    params = {
        "latitude": LAT,
        "longitude": LON,
        "start_date": start,
        "end_date": end,
        "hourly": ",".join(columns),
        "timezone": "UTC",
        "wind_speed_unit": "ms",  # same unit as OpenWeather
    }
    return to_frame(get_json(url, params), columns)


def main() -> None:
    end = (date.today() - timedelta(days=6)).isoformat()  # archive lags a few days
    weather = download(WEATHER_URL, WEATHER_COLUMNS, BACKFILL_START, end)
    air = download(AIR_URL, AIR_COLUMNS, BACKFILL_START, end)
    merged = weather.merge(air, on="timestamp", how="left").sort_values("timestamp")

    Path("data").mkdir(exist_ok=True)
    merged.to_csv("data/history.csv", index=False)
    print(f"Saved {len(merged)} rows\nMissing values per column:\n{merged.isna().sum()}")


if __name__ == "__main__":
    main()
