"""
Backend API: Auth, Search, Dashboard, Retention, Alerts
"""
import asyncio
from datetime import datetime
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from auth import create_token, decode_token, verify_password
from db import (
    get_pool,
    init_users,
    init_alerts,
    get_user_by_username,
    search_logs,
    get_dashboard_stats,
    run_retention,
    check_failed_login_rule,
    create_alert_firing,
    get_alert_rules,
    get_alert_firings,
)

app = FastAPI(title="Log Management API", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer(auto_error=False)
pool = None


# --- Models ---


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    tenant: str
    role: str


# --- Startup ---


@app.on_event("startup")
async def startup():
    import asyncio
    global pool
    pool = await get_pool()
    await init_users(pool)
    await init_alerts(pool)
    asyncio.create_task(alert_check_loop())


@app.on_event("shutdown")
async def shutdown():
    if pool:
        await pool.close()


# --- Auth dependency ---


async def get_current_user(
    creds: Optional[HTTPAuthorizationCredentials] = Depends(security),
):
    if not creds or not creds.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_token(creds.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


def require_admin(user: dict = Depends(get_current_user)):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin required")
    return user


# --- Endpoints ---


@app.post("/api/auth/login", response_model=LoginResponse)
async def login(req: LoginRequest):
    """Login with username/password. Returns JWT."""
    row = await get_user_by_username(pool, req.username)
    if not row or not verify_password(req.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = create_token(row["username"], row["tenant"], row["role"])
    return LoginResponse(
        access_token=token,
        username=row["username"],
        tenant=row["tenant"],
        role=row["role"],
    )


@app.get("/api/logs")
async def api_logs(
    tenant: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    source: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    user: dict = Depends(get_current_user),
):
    """
    Search logs. Viewer sees only their tenant; Admin sees all.
    Query: tenant, start_time, end_time (ISO), source, limit, offset.
    """
    role = user.get("role", "viewer")
    user_tenant = user.get("tenant", "")

    if role == "viewer":
        tenant_filter = user_tenant  # force tenant
    else:
        tenant_filter = tenant if tenant else "*"

    start_dt = None
    end_dt = None
    if start_time:
        try:
            start_dt = datetime.fromisoformat(start_time.replace("Z", "+00:00"))
        except ValueError:
            pass
    if end_time:
        try:
            end_dt = datetime.fromisoformat(end_time.replace("Z", "+00:00"))
        except ValueError:
            pass

    rows, total = await search_logs(
        pool,
        tenant=tenant_filter,
        start_time=start_dt,
        end_time=end_dt,
        source=source,
        limit=min(limit, 500),
        offset=offset,
    )
    return {"logs": rows, "total": total}


@app.get("/api/dashboard/stats")
async def api_dashboard_stats(user: dict = Depends(get_current_user)):
    """Top IP, User, EventType. Viewer: own tenant only."""
    tenant = user.get("tenant", "*") if user.get("role") == "admin" else user.get("tenant", "")
    if not tenant:
        tenant = "*"
    stats = await get_dashboard_stats(pool, tenant)
    return stats


@app.post("/api/admin/retention")
async def api_run_retention(
    days: int = 7,
    user: dict = Depends(require_admin),
):
    """Delete logs older than N days. Admin only. Default 7 days."""
    try:
        deleted = await run_retention(pool, days)
        return {"deleted": deleted, "retention_days": days}
    except Exception as e:
        import logging
        logging.getLogger(__name__).exception("Retention failed")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/alerts/rules")
async def api_alert_rules(user: dict = Depends(get_current_user)):
    """List alert rules."""
    rules = await get_alert_rules(pool)
    return {"rules": rules}


@app.get("/api/alerts/firing")
async def api_alert_firings(
    limit: int = 50,
    user: dict = Depends(get_current_user),
):
    """List recent alert firings."""
    firings = await get_alert_firings(pool, limit)
    return {"firings": firings}


@app.post("/api/alerts/check")
async def api_alerts_check(user: dict = Depends(require_admin)):
    """Manually trigger alert check. Admin only."""
    try:
        async with pool.acquire() as conn:
            rule = await conn.fetchrow(
                "SELECT id FROM alert_rules WHERE condition_type = 'failed_login_5min' AND enabled LIMIT 1"
            )
        if not rule:
            return {"checked": True, "fired_count": 0}
        rule_id = rule["id"]
        fired = await check_failed_login_rule(pool)
        for f in fired:
            msg = f"Failed login {f['count']}x from IP {f['ip']} within 5 min"
            log_ids = list(f["log_ids"]) if f.get("log_ids") is not None else []
            await create_alert_firing(
                pool, rule_id, msg,
                {"ip": f["ip"], "count": int(f["count"]), "log_ids": log_ids},
            )
        return {"checked": True, "fired_count": len(fired)}
    except Exception as e:
        import logging
        logging.getLogger(__name__).exception("Alert check failed")
        raise HTTPException(status_code=500, detail=str(e))


async def send_webhook(url: str, payload: dict):
    """POST alert to webhook URL."""
    try:
        import httpx
        async with httpx.AsyncClient() as client:
            await client.post(url, json=payload, timeout=5.0)
    except Exception:
        pass


async def alert_check_loop():
    """Background: check alert rules every 60 sec."""
    while True:
        await asyncio.sleep(60)
        try:
            async with pool.acquire() as conn:
                rule = await conn.fetchrow(
                    "SELECT id, webhook_url FROM alert_rules WHERE condition_type = 'failed_login_5min' AND enabled LIMIT 1"
                )
            if not rule:
                continue
            rule_id = rule["id"]
            webhook_url = rule["webhook_url"]
            fired = await check_failed_login_rule(pool)
            for f in fired:
                msg = f"Failed login {f['count']}x from IP {f['ip']} within 5 min"
                await create_alert_firing(
                    pool, rule_id, msg,
                    {"ip": f["ip"], "count": f["count"], "log_ids": f["log_ids"]},
                )
                if webhook_url:
                    await send_webhook(webhook_url, {"message": msg, "details": f})
        except Exception:
            pass


@app.get("/health")
async def health():
    return {"status": "ok"}
