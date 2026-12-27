"""Live weather and pollutants from OpenWeather."""
from src.config import LAT, LON, require_key
from src.http import get_json

BASE = "https://api.openweathermap.org/data/2.5"


def parse_weather(data: dict) -> dict:
    wind = data.get("wind", {})
    return {
        "temperature": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "precipitation": data.get("rain", {}).get("1h", 0.0),
        "wind_speed": wind.get("speed"),
        "wind_direction": wind.get("deg"),
    }


def parse_pollution(data: dict) -> dict:
    parts = data["list"][0]["components"]
    return {name: parts.get(name) for name in ("pm2_5", "pm10", "o3", "no2")}


def fetch() -> dict:
    params = {"lat": LAT, "lon": LON, "appid": require_key("OPENWEATHER_API_KEY")}
    weather = get_json(f"{BASE}/weather", {**params, "units": "metric"})
    pollution = get_json(f"{BASE}/air_pollution", params)
    return {**parse_weather(weather), **parse_pollution(pollution)}
