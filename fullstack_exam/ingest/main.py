"""
Ingest Service: Syslog (UDP 514) + HTTP POST /ingest
รับ log หลายรูปแบบ แปลงเป็น Schema กลาง แล้วเก็บลง PostgreSQL
"""
import asyncio
import json
import logging
from datetime import datetime

import aiohttp
from aiohttp import web

from config import DATABASE_URL, SYSLOG_PORT, HTTP_PORT, DEFAULT_TENANT
from db import get_pool, init_schema, insert_log
from normalizer import normalize_syslog, normalize_api_json

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

pool = None


async def handle_syslog(data: bytes, addr):
    """Handle incoming Syslog UDP packet."""
    raw = data.decode("utf-8", errors="replace").strip()
    if not raw:
        return
    try:
        normalized = normalize_syslog(raw)
        tenant = normalized.get("tenant", DEFAULT_TENANT)
        ts_str = normalized.get("@timestamp", datetime.utcnow().isoformat() + "Z")
        try:
            ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        except Exception:
            ts = datetime.utcnow()
        await insert_log(pool, tenant, ts, normalized, raw)
        log.info("Syslog from %s: %s...", addr, raw[:80])
    except Exception as e:
        log.error("Syslog parse error: %s - raw: %s", e, raw[:200])


async def syslog_server():
    """UDP listener on port 514 (Syslog)."""
    loop = asyncio.get_running_loop()
    transport, _ = await loop.create_datagram_endpoint(
        lambda: SyslogProtocol(handle_syslog),
        local_addr=("0.0.0.0", SYSLOG_PORT),
    )
    log.info("Syslog UDP listening on port %d", SYSLOG_PORT)


class SyslogProtocol(asyncio.DatagramProtocol):
    def __init__(self, handler):
        self.handler = handler

    def datagram_received(self, data, addr):
        asyncio.create_task(self.handler(data, addr))


async def ingest_handler(request: web.Request) -> web.Response:
    """POST /ingest - receive JSON log, normalize, store."""
    try:
        body = await request.json()
    except json.JSONDecodeError as e:
        return web.json_response({"error": f"Invalid JSON: {e}"}, status=400)

    if isinstance(body, list):
        items = body
    else:
        items = [body]

    count = 0
    for obj in items:
        try:
            normalized = normalize_api_json(obj)
            tenant = normalized.get("tenant", DEFAULT_TENANT)
            ts_str = normalized.get("@timestamp")
            try:
                ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            except Exception:
                ts = datetime.utcnow()
            raw = normalized.get("raw", json.dumps(obj))
            await insert_log(pool, tenant, ts, normalized, raw)
            count += 1
        except Exception as e:
            log.error("Ingest error: %s - %s", e, obj)

    return web.json_response({"ok": True, "ingested": count})


async def health_handler(request: web.Request) -> web.Response:
    return web.json_response({"status": "ok"})


def create_app():
    app = web.Application()
    app.router.add_post("/ingest", ingest_handler)
    app.router.add_get("/health", health_handler)
    return app


async def start_http():
    app = create_app()
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", HTTP_PORT)
    await site.start()
    log.info("HTTP ingest listening on port %d (POST /ingest)", HTTP_PORT)


async def main():
    global pool
    pool = await get_pool()
    await init_schema(pool)
    log.info("Database schema initialized")

    await asyncio.gather(
        syslog_server(),
        start_http(),
    )
    # Keep running
    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    asyncio.run(main())
