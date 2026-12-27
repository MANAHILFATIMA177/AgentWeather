"""Project settings. Change the city here."""
import os

from dotenv import load_dotenv

load_dotenv()

CITY = "Islamabad"
LAT, LON = 33.6844, 73.0479
BACKFILL_START = "2023-01-01"
TIMEOUT = 30


def require_key(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing {name}. Add it to your .env file.")
    return value
