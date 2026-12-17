import time
import os
import pytest
import requests

BASE = "https://sauce-demo.myshopify.com"

class PoliteSession(requests.Session):
    """Waits before each request and retries if the store says 429."""
    def request(self, *args, **kwargs):
        for attempt in range(3):
            time.sleep(20 if os.getenv("CI") else 3)
            r = super().request(*args, **kwargs)
            if r.status_code != 429:
                return r
            if attempt < 2:
                time.sleep(min(float(r.headers.get("Retry-After", 30)), 60))
        (pytest.skip if os.getenv("CI") else pytest.fail)("Still blocked (429) after 3 tries")

@pytest.fixture
def api():
    with PoliteSession() as s:
        yield s

@pytest.fixture(scope="session")   # look up the ID only once per run
def variant_id():
    with PoliteSession() as s:
        r = s.get(f"{BASE}/products/grey-jacket.js", timeout=10)
        r.raise_for_status()
        return next(v["id"] for v in r.json()["variants"] if v["available"])