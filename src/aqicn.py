"""Live station AQI from AQICN."""
from src.config import LAT, LON, require_key
from src.http import get_json


def parse(data: dict) -> dict:
    if data.get("status") != "ok":
        raise RuntimeError("AQICN returned an error")
    info = data["data"]
    aqi = info.get("aqi")
    return {
        # AQICN sends "-" when the station has no reading.
        "aqi": float(aqi) if str(aqi).isdigit() else None,
        "aqi_station": info.get("city", {}).get("name"),
        "aqi_time": info.get("time", {}).get("iso"),
    }


def fetch() -> dict:
    url = f"https://api.waqi.info/feed/geo:{LAT};{LON}/"
    return parse(get_json(url, {"token": require_key("AQICN_TOKEN")}))
