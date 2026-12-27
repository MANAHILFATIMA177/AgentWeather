"""Build one record for the current hour. A failed source does not stop the other."""
from datetime import datetime, timezone

from src import aqicn, openweather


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
    return record


if __name__ == "__main__":
    print(build_record({"openweather": openweather.fetch, "aqicn": aqicn.fetch}))
