"""Create model features and 24-hour-ahead targets from cleaned data."""
from pathlib import Path

import numpy as np
import pandas as pd

from src.cleaning import clean

HORIZON = 24
TREND_COLUMNS = ["aqi", "temperature", "humidity", "precipitation", "uv_index", "wind_speed", "pm2_5"]
TARGETS = ["aqi", "temperature", "humidity", "precipitation", "uv_index", "wind_u", "wind_v"]


def add_wind_components(frame: pd.DataFrame) -> pd.DataFrame:
    radians = np.deg2rad(frame["wind_direction"])
    frame["wind_u"] = -frame["wind_speed"] * np.sin(radians)
    frame["wind_v"] = -frame["wind_speed"] * np.cos(radians)
    return frame


def add_features(frame: pd.DataFrame) -> pd.DataFrame:
    frame = add_wind_components(frame.copy())
    time = frame["timestamp"].dt
    frame["hour"], frame["day"], frame["month"] = time.hour, time.day, time.month
    for column in TREND_COLUMNS:
        frame[f"{column}_change_1h"] = frame[column].diff()
        frame[f"{column}_mean_3h"] = frame[column].rolling(3).mean()
        frame[f"{column}_mean_24h"] = frame[column].rolling(24).mean()
    return frame


def add_targets(frame: pd.DataFrame) -> pd.DataFrame:
    """The newest 24 rows get no target. They are used for forecasting only."""
    frame = frame.copy()
    for column in TARGETS:
        frame[f"target_{column}"] = frame[column].shift(-HORIZON)
    rain = (frame["target_precipitation"] > 0.1).astype(float)
    frame["target_rain"] = rain.where(frame["target_precipitation"].notna())
    return frame


def main() -> None:
    history = pd.read_csv("data/history.csv")
    result = add_targets(add_features(clean(history)))
    Path("data").mkdir(exist_ok=True)
    result.to_csv("data/features.csv", index=False)
    print(f"Rows: {len(result)}, columns: {len(result.columns)}")
    print(f"Rows without target: {result['target_temperature'].isna().sum()}")
    print(f"Share of rainy hours: {result['target_rain'].mean():.1%}")


if __name__ == "__main__":
    main()
