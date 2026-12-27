"""GET JSON with a few retries, so one network blip does not stop the run."""
import time

import requests

from src.config import TIMEOUT


def get_json(url: str, params: dict, retries: int = 3) -> dict:
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, params=params, timeout=TIMEOUT)
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as error:
            if attempt == retries:
                # Do not include the URL: it can contain an API key.
                raise RuntimeError(f"Request failed: {type(error).__name__}") from None
            time.sleep(2**attempt)
