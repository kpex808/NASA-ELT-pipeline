import requests
from datetime import date, timedelta
from pathlib import Path
import json
import time
import os
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
API_KEY = os.environ["NASA_API_KEY"]

BROWSE_URL = "https://api.nasa.gov/neo/rest/v1/neo/browse"
FEED_URL = "https://api.nasa.gov/neo/rest/v1/feed"
FEED_START = date(2026, 11, 5)
FEED_END = date(2027, 12, 31)
# Five pages of 20. Full catalog is about 3200 pages. Also, these asteroids are not the same as the ones in the feed. 
# It shows orbital classes of other asteroids. The purpose is only to demonstrate pagination
BROWSE_PAGES = 5

RETRY_STATUSES = {408, 429, 500, 502, 503, 504}
HEADERS = {"User-Agent": "elt-practice/0.1"}
TIMEOUT_SECONDS = 30
ATTEMPTS = 3

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "asteroids"
FEED_STATE = RAW_DIR / "feed_state.json"


def get(url, params):
    response = None
    for attempt in range(ATTEMPTS):
        if attempt:
            wait = 2 ** (attempt - 1)
            if response is not None and response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                if retry_after and retry_after.isdigit():
                    wait = int(retry_after)
            print(f"Attempt {attempt + 1}, wait {wait}s")
            time.sleep(wait)

        try:
            response = requests.get(url, headers=HEADERS, params=params, timeout=TIMEOUT_SECONDS)
        except (requests.Timeout, requests.ConnectionError):
            response = None
            continue

        print(f"Status: {response.status_code}")
        if response.status_code not in RETRY_STATUSES:
            break

    if response is None:
        raise requests.RequestException(f"After {ATTEMPTS} attempts without response.")
    if response.status_code >= 400:
        raise requests.HTTPError(f"Request failed with status {response.status_code}")
    return response.json()


def drop_key(payload):
    # NeoWs shows the API key in links. Those URLs are not needed.
    payload.pop("links", None)
    objects = payload["near_earth_objects"]
    if isinstance(objects, dict):
        objects = [asteroid for day in objects.values() for asteroid in day]
    for asteroid in objects:
        asteroid.pop("links", None)
        sentry = asteroid.get("sentry_data")
        if sentry:
            asteroid["sentry_data"] = sentry.split("?")[0]
    return payload


def save(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"saved {path.name}")


def extract_feed():
    start = FEED_START
    if FEED_STATE.exists():
        # next_start is the day after the last saved window.
        start = date.fromisoformat(json.loads(FEED_STATE.read_text(encoding="utf-8"))["next_start"])

    while start <= FEED_END:
        # days=6: start and end both count, and the feed allows at most 7 calendar days.
        window_end = min(start + timedelta(days=6), FEED_END)
        payload = drop_key(get(FEED_URL, {
            "start_date": start.isoformat(),
            "end_date": window_end.isoformat(),
            "api_key": API_KEY,
        }))
        save(RAW_DIR / "feed" / f"feed_{start.isoformat()}_{window_end.isoformat()}.json", payload)
        # The window already includes window_end, so the next window starts the following day.
        start = window_end + timedelta(days=1)
        FEED_STATE.write_text(json.dumps({"next_start": start.isoformat()}), encoding="utf-8")


def extract_browse():
    for page in range(BROWSE_PAGES):
        payload = drop_key(get(BROWSE_URL, {
            "page": page,
            "size": 20,
            "api_key": API_KEY,
        }))
        save(RAW_DIR / "browse" / f"page_{page:05d}.json", payload)


if __name__ == "__main__":
    extract_feed()
    extract_browse()
