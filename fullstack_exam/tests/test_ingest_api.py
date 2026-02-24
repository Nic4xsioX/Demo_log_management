"""
Test: Ingest API (POST /ingest)
รัน: python -m pytest tests/test_ingest_api.py -v
ต้องรัน ingest + postgres ก่อน
"""
import os
import sys

try:
    import requests
    import pytest
except ImportError:
    requests = None
    pytest = None

INGEST_URL = os.getenv("INGEST_URL", "http://localhost:8080")


def test_ingest_health():
    """GET /health returns ok."""
    r = requests.get(f"{INGEST_URL}/health", timeout=5)
    assert r.status_code == 200
    assert r.json().get("status") == "ok"


def test_ingest_post_single():
    """POST /ingest with single JSON log returns ok."""
    payload = {
        "tenant": "testTenant",
        "source": "api",
        "event_type": "test_event",
        "user": "testuser",
        "ip": "192.168.1.1",
        "@timestamp": "2025-08-20T12:00:00Z",
    }
    r = requests.post(f"{INGEST_URL}/ingest", json=payload, timeout=5)
    assert r.status_code == 200
    j = r.json()
    assert j.get("ok") is True
    assert j.get("ingested", 0) >= 1


def test_ingest_post_batch():
    """POST /ingest with array of logs returns ok."""
    payloads = [
        {"tenant": "demoA", "source": "api", "event_type": "batch_test", "ip": "10.0.0.1", "@timestamp": "2025-08-20T12:00:00Z"},
        {"tenant": "demoB", "source": "api", "event_type": "batch_test", "ip": "10.0.0.2", "@timestamp": "2025-08-20T12:01:00Z"},
    ]
    r = requests.post(f"{INGEST_URL}/ingest", json=payloads, timeout=5)
    assert r.status_code == 200
    j = r.json()
    assert j.get("ok") is True
    assert j.get("ingested", 0) >= 2


def test_ingest_invalid_json_returns_400():
    """POST /ingest with invalid JSON returns 400."""
    r = requests.post(
        f"{INGEST_URL}/ingest",
        data="not json",
        headers={"Content-Type": "application/json"},
        timeout=5,
    )
    assert r.status_code == 400


if __name__ == "__main__":
    if not requests:
        print("pip install requests pytest")
        sys.exit(1)
    if pytest:
        pytest.main([__file__, "-v"])
    else:
        for name in dir():
            if name.startswith("test_"):
                fn = globals()[name]
                if callable(fn):
                    print(f"Running {name}...")
                    fn()
                    print("OK")
