"""Database: connection and queries."""
import json
from datetime import datetime
from typing import Optional

import asyncpg

from config import DATABASE_URL


async def get_pool():
    return await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=10)


async def init_users(pool):
    """Create users table and seed. Use proper bcrypt hashes."""
    from auth import hash_password
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
              id SERIAL PRIMARY KEY,
              username VARCHAR(64) UNIQUE NOT NULL,
              password_hash VARCHAR(255) NOT NULL,
              tenant VARCHAR(64) NOT NULL,
              role VARCHAR(32) NOT NULL DEFAULT 'viewer'
            )
        """)
        # Seed or update
        for u, p, t, r in [
            ("admin", "admin123", "*", "admin"),
            ("viewer1", "viewer1123", "demoA", "viewer"),
            ("viewer2", "viewer2123", "demoB", "viewer"),
        ]:
            ph = hash_password(p)
            await conn.execute(
                """
                INSERT INTO users (username, password_hash, tenant, role)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (username) DO UPDATE SET password_hash = EXCLUDED.password_hash
                """,
                u, ph, t, r,
            )


async def get_user_by_username(pool, username: str):
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT id, username, password_hash, tenant, role FROM users WHERE username = $1",
            username,
        )
        return row


async def search_logs(
    pool,
    tenant: str | None,
    start_time: datetime | None,
    end_time: datetime | None,
    source: str | None,
    limit: int = 100,
    offset: int = 0,
):
    """Search logs with filters. tenant='*' means all tenants (Admin)."""
    conditions = []
    args = []
    i = 1

    if tenant and tenant != "*":
        conditions.append(f"tenant = ${i}")
        args.append(tenant)
        i += 1

    if start_time:
        conditions.append(f"timestamp >= ${i}")
        args.append(start_time)
        i += 1

    if end_time:
        conditions.append(f"timestamp <= ${i}")
        args.append(end_time)
        i += 1

    if source:
        conditions.append(f"data->>'source' = ${i}")
        args.append(source)
        i += 1

    where = " AND ".join(conditions) if conditions else "1=1"
    nn = len(args)
    args.extend([limit, offset])

    async with pool.acquire() as conn:
        rows = await conn.fetch(
            f"""
            SELECT id, tenant, timestamp, data, raw
            FROM logs
            WHERE {where}
            ORDER BY timestamp DESC
            LIMIT ${nn + 1} OFFSET ${nn + 2}
            """,
            *args,
        )

        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM logs WHERE {where}",
            *args[:-2],
        )

    return [
        {
            "id": r["id"],
            "tenant": r["tenant"],
            "timestamp": r["timestamp"].isoformat() if r["timestamp"] else None,
            "data": r["data"],
            "raw": r["raw"],
        }
        for r in rows
    ], total


async def get_dashboard_stats(pool, tenant: str | None):
    """Top IP, User, EventType. tenant='*' = all."""
    where = "1=1" if tenant == "*" or not tenant else "tenant = $1"
    args = [] if tenant == "*" or not tenant else [tenant]

    async with pool.acquire() as conn:
        top_ip = await conn.fetch(
            f"""
            SELECT data->>'src_ip' as ip, COUNT(*) as cnt
            FROM logs
            WHERE {where} AND data->>'src_ip' != '' AND data->>'src_ip' IS NOT NULL
            GROUP BY data->>'src_ip'
            ORDER BY cnt DESC
            LIMIT 10
            """,
            *args,
        )
        top_user = await conn.fetch(
            f"""
            SELECT data->>'user' as u, COUNT(*) as cnt
            FROM logs
            WHERE {where} AND data->>'user' != '' AND data->>'user' IS NOT NULL
            GROUP BY data->>'user'
            ORDER BY cnt DESC
            LIMIT 10
            """,
            *args,
        )
        top_event = await conn.fetch(
            f"""
            SELECT data->>'event_type' as evt, COUNT(*) as cnt
            FROM logs
            WHERE {where} AND data->>'event_type' != '' AND data->>'event_type' IS NOT NULL
            GROUP BY data->>'event_type'
            ORDER BY cnt DESC
            LIMIT 10
            """,
            *args,
        )

    return {
        "top_ip": [{"ip": r["ip"], "count": r["cnt"]} for r in top_ip],
        "top_user": [{"user": r["u"], "count": r["cnt"]} for r in top_user],
        "top_event": [{"event_type": r["evt"], "count": r["cnt"]} for r in top_event],
    }


async def run_retention(pool, days: int = 7) -> int:
    """Delete logs older than N days. Returns deleted count."""
    n = max(1, int(days))
    async with pool.acquire() as conn:
        # ใช้จำนวนวันเป็น integer คูณ interval '1 day' (asyncpg รับ int ได้)
        rows = await conn.fetch(
            "DELETE FROM logs WHERE timestamp < NOW() - interval '1 day' * $1 RETURNING id",
            n,
        )
    return len(rows)


# --- Alerts ---


async def init_alerts(pool):
    """Create alert_rules and alert_firings tables + seed default rule."""
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS alert_rules (
              id SERIAL PRIMARY KEY,
              name VARCHAR(128) NOT NULL,
              condition_type VARCHAR(64) NOT NULL,
              params JSONB DEFAULT '{}',
              webhook_url TEXT,
              enabled BOOLEAN DEFAULT true,
              created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS alert_firings (
              id SERIAL PRIMARY KEY,
              rule_id INT REFERENCES alert_rules(id),
              message TEXT,
              details JSONB,
              created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        r = await conn.fetchval("SELECT COUNT(*) FROM alert_rules WHERE condition_type = 'failed_login_5min'")
        if r == 0:
            await conn.execute("""
                INSERT INTO alert_rules (name, condition_type, params, enabled)
                VALUES ('Failed Login Same IP 5min', 'failed_login_5min', '{"min_count": 2, "window_minutes": 5}', true)
            """)


async def check_failed_login_rule(pool) -> list[dict]:
    """
    Check: ล็อกอินล้มเหลวซ้ำจาก IP เดิมภายใน 5 นาที
    Returns list of fired alerts.
    """
    async with pool.acquire() as conn:
        rows = await conn.fetch("""
            WITH recent AS (
                SELECT id, tenant, timestamp,
                       COALESCE(data->>'src_ip', data->>'ip') as ip
                FROM logs
                WHERE timestamp >= NOW() - INTERVAL '5 minutes'
                  AND data->>'event_type' IN ('LogonFailed', 'app_login_failed')
                  AND COALESCE(data->>'src_ip', data->>'ip') != ''
                  AND COALESCE(data->>'src_ip', data->>'ip') IS NOT NULL
            ),
            grouped AS (
                SELECT ip, COUNT(*) as cnt, array_agg(id) as log_ids
                FROM recent
                GROUP BY ip
                HAVING COUNT(*) >= 2
            )
            SELECT ip, cnt, log_ids FROM grouped
        """)
    return [{"ip": r["ip"], "count": r["cnt"], "log_ids": r["log_ids"]} for r in rows]


async def create_alert_firing(pool, rule_id: int, message: str, details: dict) -> int:
    # Ensure details is JSON-serializable for asyncpg JSONB
    details_json = json.dumps(details) if isinstance(details, dict) else "{}"
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO alert_firings (rule_id, message, details)
            VALUES ($1, $2, $3::jsonb)
            RETURNING id
            """,
            rule_id, message, details_json,
        )
        return row["id"] if row else 0


async def get_alert_rules(pool):
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT id, name, condition_type, params, webhook_url, enabled, created_at FROM alert_rules ORDER BY id"
        )
    return [
        {
            "id": r["id"],
            "name": r["name"],
            "condition_type": r["condition_type"],
            "params": r["params"],
            "webhook_url": r["webhook_url"],
            "enabled": r["enabled"],
            "created_at": r["created_at"].isoformat() if r["created_at"] else None,
        }
        for r in rows
    ]


async def get_alert_firings(pool, limit: int = 50):
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT f.id, f.rule_id, r.name as rule_name, f.message, f.details, f.created_at
            FROM alert_firings f
            JOIN alert_rules r ON r.id = f.rule_id
            ORDER BY f.created_at DESC
            LIMIT $1
            """,
            limit,
        )
    return [
        {
            "id": r["id"],
            "rule_id": r["rule_id"],
            "rule_name": r["rule_name"],
            "message": r["message"],
            "details": r["details"],
            "created_at": r["created_at"].isoformat() if r["created_at"] else None,
        }
        for r in rows
    ]
