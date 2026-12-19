import requests
from datetime import datetime, timezone
from pathlib import Path
import json
import time

API_DOC = "https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html"
API_URL = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
RETRY_STATUSES = {408, 429, 500, 502, 503, 504}
HEADERS = {"User-Agent": "elt-practice/0.1"}
TIMEOUT_SECONDS = 30
ATTEMPTS = 3
PARAMS = {
    "query": "select pl_name, hostname, sy_snum, sy_pnum, discoverymethod, disc_year, disc_facility, pl_rade, pl_bmasse, pl_bmassprov, pl_orbper, pl_eqt, st_spectype, st_teff, st_rad, sy_dist, ra, dec, pl_controv_flag from pscomppars",
    "format": "json"
}

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "exoplanets"

def extract():
    print(f"API: {API_URL}")
    print(f"Parameter: {PARAMS}")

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
            response = requests.get(API_URL, headers=HEADERS, params=PARAMS, timeout=TIMEOUT_SECONDS)
        except (requests.Timeout, requests.ConnectionError):
            response = None
            continue

        print(f"final URL: {response.url}")
        print(f"Status: {response.status_code}")
        if response.status_code not in RETRY_STATUSES:
            break

    if response is None:
        raise requests.RequestException(f"After {ATTEMPTS} attempts without response.")
    response.raise_for_status()
    payload = response.json()
    return payload 

def save_raw(payload):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = RAW_DIR / f"exoplanets_{stamp}.json"
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


if __name__ == "__main__":
    data = extract()
    print(f"{len(data)} planets")
    saved = save_raw(data)
    print(f"saved raw data: {saved}")