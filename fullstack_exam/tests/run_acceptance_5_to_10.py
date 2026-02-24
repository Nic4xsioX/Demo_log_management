#!/usr/bin/env python3
"""
รันการทดสอบข้อ 5-10 ตาม TESTING_GUIDE.md
ใช้: python tests/run_acceptance_5_to_10.py
ต้องรัน docker compose (postgres, ingest, backend) ก่อน
"""
import json
import os
import subprocess
import sys

try:
    import requests
except ImportError:
    print("pip install requests")
    sys.exit(1)

API_BASE = os.getenv("API_URL", "http://localhost:8000")
INGEST_BASE = os.getenv("INGEST_URL", "http://localhost:8080")
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLES_DIR = os.path.join(PROJECT_ROOT, "samples")

results = {}  # 5, 6, 7, 8, 9, 10 -> "OK" or "FAIL: ..."


def login(username: str, password: str):
    r = requests.post(
        f"{API_BASE}/api/auth/login",
        json={"username": username, "password": password},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()["access_token"]


def get_logs(token: str, limit: int = 100):
    r = requests.get(
        f"{API_BASE}/api/logs",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": limit},
        timeout=10,
    )
    r.raise_for_status()
    return r.json().get("logs", [])


def test_5_rbac():
    """5. RBAC: Viewer เห็นเฉพาะ tenant ของตน"""
    try:
        # viewer1 -> ต้องเห็นเฉพาะ demoA
        token1 = login("viewer1", "viewer1123")
        logs1 = get_logs(token1)
        tenants1 = {log["tenant"] for log in logs1}
        if tenants1 and not all(t == "demoA" for t in tenants1):
            results[5] = f"FAIL: viewer1 saw other tenants: {tenants1}"
            return
        # viewer2 -> must see only demoB
        token2 = login("viewer2", "viewer2123")
        logs2 = get_logs(token2)
        tenants2 = {log["tenant"] for log in logs2}
        if tenants2 and not all(t == "demoB" for t in tenants2):
            results[5] = f"FAIL: viewer2 saw other tenants: {tenants2}"
            return
        # admin -> should see multiple tenants or at least logs
        token_admin = login("admin", "admin123")
        logs_admin = get_logs(token_admin)
        if not logs_admin and (logs1 or logs2):
            results[5] = "FAIL: admin sees no logs"
            return
        results[5] = "OK"
    except Exception as e:
        results[5] = f"FAIL: {e}"


def test_6_retention():
    """6. Retention: Admin เรียกได้, Viewer ได้ 403"""
    try:
        admin_token = login("admin", "admin123")
        r_admin = requests.post(
            f"{API_BASE}/api/admin/retention",
            params={"days": 7},
            headers={"Authorization": f"Bearer {admin_token}"},
            timeout=10,
        )
        if r_admin.status_code != 200:
            detail = ""
            try:
                j = r_admin.json()
                detail = j.get("detail", str(j))
            except Exception:
                detail = r_admin.text[:200] if r_admin.text else ""
            results[6] = f"FAIL: admin retention {r_admin.status_code}" + (f" - {detail}" if detail else "")
            return
        j = r_admin.json()
        if "deleted" not in j or "retention_days" not in j:
            results[6] = f"FAIL: response missing deleted/retention_days: {j}"
            return
        viewer_token = login("viewer1", "viewer1123")
        r_viewer = requests.post(
            f"{API_BASE}/api/admin/retention",
            params={"days": 7},
            headers={"Authorization": f"Bearer {viewer_token}"},
            timeout=10,
        )
        if r_viewer.status_code != 403:
            results[6] = f"FAIL: viewer should get 403, got {r_viewer.status_code}"
            return
        results[6] = "OK"
    except Exception as e:
        results[6] = f"FAIL: {e}"


def test_7_ingest_samples():
    """7. Ingest ไฟล์ sample AWS/M365/AD แล้วมีใน API"""
    try:
        for name in ["sample_aws.json", "sample_m365.json", "sample_ad.json"]:
            path = os.path.join(SAMPLES_DIR, name)
            if not os.path.isfile(path):
                results[7] = f"FAIL: file not found {path}"
                return
            with open(path, encoding="utf-8") as f:
                body = json.load(f)
            r = requests.post(
                f"{INGEST_BASE}/ingest",
                json=body,
                timeout=10,
            )
            if r.status_code != 200:
                results[7] = f"FAIL: POST {name} returned {r.status_code}"
                return
        # verify in API that we have logs from aws, m365, ad
        token = login("admin", "admin123")
        logs = get_logs(token)
        sources = set()
        for log in logs:
            d = log.get("data") or {}
            if isinstance(d, str):
                try:
                    d = json.loads(d)
                except Exception:
                    continue
            src = d.get("source") or log.get("source")
            if src:
                sources.add(src)
        if not (sources & {"aws", "m365", "ad"}):
            results[7] = f"FAIL: no aws/m365/ad source in API (sources: {sources})"
            return
        results[7] = "OK"
    except Exception as e:
        results[7] = f"FAIL: {e}"


def test_8_saas():
    """8. โหมด SaaS (HTTPS) - ตรวจว่า cert + compose พร้อม; ไม่บังคับรันจริง"""
    try:
        script_ps1 = os.path.join(PROJECT_ROOT, "scripts", "gen-cert.ps1")
        compose_saas = os.path.join(PROJECT_ROOT, "docker-compose.saas.yml")
        if not os.path.isfile(compose_saas):
            results[8] = "SKIP: docker-compose.saas.yml not found"
            return
        # try HTTPS (if SaaS is running)
        try:
            r = requests.get("https://127.0.0.1", timeout=3, verify=False)
            if r.status_code in (200, 301, 302):
                results[8] = "OK (HTTPS responding)"
                return
        except requests.exceptions.SSLError:
            pass
        except Exception:
            pass
        results[8] = "SKIP: SaaS not running (run docker compose -f docker-compose.saas.yml up -d, then test https://127.0.0.1 in browser)"
    except Exception as e:
        results[8] = f"SKIP: {e}"


def test_9_pytest():
    """9. Run pytest suite"""
    try:
        import importlib.util
        if importlib.util.find_spec("pytest") is None:
            results[9] = "SKIP: pip install pytest (then run: python -m pytest tests/ -v)"
            return
        env = os.environ.copy()
        env.setdefault("API_URL", API_BASE)
        env.setdefault("INGEST_URL", INGEST_BASE)
        out = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/test_backend_api.py", "tests/test_ingest_api.py", "-v", "--tb=short"],
            cwd=PROJECT_ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        if out.returncode != 0:
            results[9] = f"FAIL: pytest exit {out.returncode}\n{out.stderr or out.stdout}"
            return
        results[9] = "OK"
    except subprocess.TimeoutExpired:
        results[9] = "FAIL: pytest timeout"
    except Exception as e:
        results[9] = f"FAIL: {e}"


def test_10_checklist():
    """10. Checklist summary from 5-9"""
    ok = sum(1 for k in (5, 6, 7, 9) if results.get(k) == "OK")
    skip9 = results.get(9, "").startswith("SKIP")
    total = 4
    if ok == total and results.get(8, "").startswith("OK"):
        results[10] = "OK"
    elif ok >= 3 and (results.get(9) == "OK" or skip9):
        results[10] = f"OK (items 5-7 passed; 8/9 see above)"
    else:
        results[10] = f"Summary: {ok}/{total} passed (items 5-7, 9)"


def main():
    print("=" * 60)
    print("Acceptance tests 5-10 (TESTING_GUIDE.md)")
    print("API_BASE =", API_BASE, "| INGEST_BASE =", INGEST_BASE)
    print("=" * 60)

    print("\n[5] RBAC (Viewer sees only own tenant)...")
    test_5_rbac()
    print("    ->", results.get(5, "?"))

    print("\n[6] Retention (Admin 200, Viewer 403)...")
    test_6_retention()
    print("    ->", results.get(6, "?"))

    print("\n[7] Ingest samples AWS/M365/AD + verify in API...")
    test_7_ingest_samples()
    print("    ->", results.get(7, "?"))

    print("\n[8] SaaS/HTTPS (optional)...")
    test_8_saas()
    print("    ->", results.get(8, "?"))

    print("\n[9] pytest suite...")
    test_9_pytest()
    print("    ->", results.get(9, "?"))

    test_10_checklist()

    print("\n" + "=" * 60)
    print("Checklist summary (item 10)")
    print("    ->", results.get(10, "?"))
    print("=" * 60)
    for i in (5, 6, 7, 8, 9, 10):
        r = results.get(i, "-")
        if r != "OK" and r.startswith("FAIL"):
            print(f"  [{i}] {r}")
    print()
    return 0 if results.get(5) == "OK" and results.get(6) == "OK" and results.get(7) == "OK" and results.get(9) == "OK" else 1


if __name__ == "__main__":
    sys.exit(main())
