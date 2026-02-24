"""
Test: Backend API (Day 3)
รัน: python -m pytest tests/test_backend_api.py -v
หรือ: python tests/test_backend_api.py (standalone)
"""
import os
import sys

try:
    import requests
    import pytest
except ImportError:
    requests = None
    pytest = None

BASE = os.getenv("API_URL", "http://localhost:8000")


def test_login():
    """Login with admin credentials and get JWT."""
    r = requests.post(
        f"{BASE}/api/auth/login",
        json={"username": "admin", "password": "admin123"},
        timeout=5,
    )
    assert r.status_code == 200
    j = r.json()
    assert "access_token" in j
    assert j["role"] == "admin"
    assert j["tenant"] == "*"


def test_search_logs_requires_auth():
    """GET /api/logs without token returns 401."""
    r = requests.get(f"{BASE}/api/logs", timeout=5)
    assert r.status_code == 401


def test_search_logs_with_token():
    """Admin can search logs."""
    login = requests.post(
        f"{BASE}/api/auth/login",
        json={"username": "admin", "password": "admin123"},
        timeout=5,
    )
    token = login.json()["access_token"]
    r = requests.get(
        f"{BASE}/api/logs",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": 5},
        timeout=5,
    )
    assert r.status_code == 200
    j = r.json()
    assert "logs" in j
    assert "total" in j


def test_viewer_sees_only_own_tenant():
    """Viewer1 (tenant demoA) sees only demoA logs."""
    login = requests.post(
        f"{BASE}/api/auth/login",
        json={"username": "viewer1", "password": "viewer1123"},
        timeout=5,
    )
    token = login.json()["access_token"]
    r = requests.get(
        f"{BASE}/api/logs",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": 50},
        timeout=5,
    )
    assert r.status_code == 200
    logs = r.json()["logs"]
    for log in logs:
        assert log["tenant"] == "demoA", f"Viewer should see only demoA, got {log['tenant']}"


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
