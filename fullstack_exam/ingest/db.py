"""Database: init schema and insert logs."""
import asyncpg
import json
from datetime import datetime
from config import DATABASE_URL

INIT_SQL = """
CREATE TABLE IF NOT EXISTS logs (
  id          BIGSERIAL PRIMARY KEY,
  tenant      VARCHAR(64) NOT NULL,
  timestamp   TIMESTAMPTZ NOT NULL,
  data        JSONB NOT NULL,
  raw         TEXT,
  created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_logs_tenant ON logs(tenant);
CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_logs_data_gin ON logs USING GIN (data jsonb_path_ops);
"""


async def get_pool():
    return await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)


async def init_schema(pool):
    async with pool.acquire() as conn:
        await conn.execute(INIT_SQL)


async def insert_log(pool, tenant: str, ts: datetime, data: dict, raw: str = None):
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO logs (tenant, timestamp, data, raw)
            VALUES ($1, $2, $3, $4)
            """,
            tenant,
            ts,
            json.dumps(data),
            raw,
        )
