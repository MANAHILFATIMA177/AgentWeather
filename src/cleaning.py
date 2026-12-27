"""Put data on a strict hourly grid and fill gaps using past values only."""
import pandas as pd


def clean(frame: pd.DataFrame, short_gap: int = 3) -> pd.DataFrame:
    frame = frame.copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    frame = frame.drop_duplicates("timestamp", keep="last").set_index("timestamp").sort_index()
    frame = frame.asfreq("h")  # missing hours become empty rows

    values = frame.select_dtypes("number").columns
    missing = frame[values].isna().any(axis=1)
    # Short gaps: repeat the last value. Longer gaps: same hour on the previous day.
    frame[values] = frame[values].ffill(limit=short_gap)
    frame[values] = frame[values].fillna(frame[values].shift(24))
    frame["imputed"] = missing.astype(int)
    return frame.reset_index()
