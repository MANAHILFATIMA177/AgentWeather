"""Build one record for the current hour. A failed source does not stop the others."""
from datetime import datetime, timezone

from src import aqicn, openmeteo_live, openweather


def resolve_aqi(record: dict) -> dict:
    """Source priority: nearby AQICN station first, then the Open-Meteo model."""
    if record.get("aqi") is not None:
        record["aqi_source"] = "station"
    elif record.get("model_aqi") is not None:
        record["aqi"] = record["model_aqi"]
        record["aqi_source"] = "model"
    else:
        record["aqi"] = None
        record["aqi_source"] = "missing"
    return record


def build_record(sources: dict) -> dict:
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    record = {"timestamp": now.isoformat()}
    for name, fetch in sources.items():
        try:
            record.update(fetch())
            record[f"{name}_ok"] = True
        except Exception as error:
            print(f"{name} failed: {error}")
            record[f"{name}_ok"] = False
    return resolve_aqi(record)


if __name__ == "__main__":
    print(
        build_record(
            {
                "openweather": openweather.fetch,
                "aqicn": aqicn.fetch,
                "openmeteo": openmeteo_live.fetch,
            }
        )
    )
