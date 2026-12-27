"""Current model-based AQI and UV from Open-Meteo."""
from src.config import LAT, LON
from src.http import get_json

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def parse(data: dict) -> dict:
    current = data["current"]
    return {"model_aqi": current.get("us_aqi"), "uv_index": current.get("uv_index")}


def fetch() -> dict:
    params = {"latitude": LAT, "longitude": LON, "current": "us_aqi,uv_index"}
    return parse(get_json(URL, params))
