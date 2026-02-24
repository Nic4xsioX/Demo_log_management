#!/usr/bin/env python3
"""
ทดสอบ Backend API - Day 3
ใช้: python test_api.py (หลังรัน backend แล้ว)
"""
import os
import sys

try:
    import requests
except ImportError:
    print("pip install requests")
    sys.exit(1)

BASE = os.getenv("API_URL", "http://localhost:8000")


def main():
    # Login
    r = requests.post(
        f"{BASE}/api/auth/login",
        json={"username": "admin", "password": "admin123"},
        timeout=5,
    )
    r.raise_for_status()
    data = r.json()
    token = data["access_token"]
    print(f"Login OK: {data['username']} / tenant={data['tenant']} / role={data['role']}")

    headers = {"Authorization": f"Bearer {token}"}

    # Search logs (Admin sees all)
    r = requests.get(f"{BASE}/api/logs", headers=headers, params={"limit": 5}, timeout=5)
    r.raise_for_status()
    j = r.json()
    print(f"GET /api/logs OK: total={j['total']}, logs={len(j['logs'])}")

    # Dashboard stats
    r = requests.get(f"{BASE}/api/dashboard/stats", headers=headers, timeout=5)
    r.raise_for_status()
    print(f"GET /api/dashboard/stats OK: top_ip={len(r.json().get('top_ip', []))}")

    # Login as Viewer (demoA)
    r = requests.post(
        f"{BASE}/api/auth/login",
        json={"username": "viewer1", "password": "viewer1123"},
        timeout=5,
    )
    r.raise_for_status()
    token2 = r.json()["access_token"]
    headers2 = {"Authorization": f"Bearer {token2}"}

    # Viewer sees only demoA tenant
    r = requests.get(f"{BASE}/api/logs", headers=headers2, params={"limit": 10}, timeout=5)
    r.raise_for_status()
    logs = r.json()["logs"]
    tenants = {x["tenant"] for x in logs}
    assert tenants <= {"demoA"}, f"Viewer should see only demoA, got {tenants}"
    print(f"Viewer1 sees only tenant demoA: OK")

    # Retention (Admin only)
    r = requests.post(f"{BASE}/api/admin/retention", headers=headers, params={"days": 7}, timeout=5)
    r.raise_for_status()
    print(f"POST /api/admin/retention OK: deleted={r.json().get('deleted', 0)}")

    print("\nAll tests passed.")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as e:
        print(f"Error: {e}")
        if e.response is not None:
            print(e.response.text)
        sys.exit(1)
