"""Live station AQI from AQICN. Readings from far-away stations are rejected."""
from math import asin, cos, radians, sin, sqrt

from src.config import LAT, LON, require_key
from src.http import get_json

MAX_KM = 50


def distance_km(lat1, lon1, lat2, lon2) -> float:
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(a))


def parse(data: dict) -> dict:
    if data.get("status") != "ok":
        raise RuntimeError("AQICN returned an error")
    info = data["data"]
    city = info.get("city", {})
    geo = city.get("geo")
    km = distance_km(LAT, LON, float(geo[0]), float(geo[1])) if geo else None
    aqi = info.get("aqi")
    usable = str(aqi).isdigit() and km is not None and km <= MAX_KM
    return {
        "aqi": float(aqi) if usable else None,
        "aqi_station": city.get("name"),
        "aqi_station_km": None if km is None else round(km),
        "aqi_time": info.get("time", {}).get("iso"),
    }


def fetch() -> dict:
    url = f"https://api.waqi.info/feed/geo:{LAT};{LON}/"
    return parse(get_json(url, {"token": require_key("AQICN_TOKEN")}))
