#!/usr/bin/env python3
"""
ตรวจสอบว่ามี log ใน DB หรือยัง (Day 2 verification)
ใช้: python verify_logs.py [--url DATABASE_URL]
"""
import argparse
import os
import sys

try:
    import asyncpg
except ImportError:
    print(" pip install asyncpg")
    sys.exit(1)


async def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--url",
        default=os.getenv(
            "DATABASE_URL",
            "postgresql://logadmin:logadmin123@localhost:5432/logdb"
        ),
    )
    args = p.parse_args()

    try:
        conn = await asyncpg.connect(args.url)
        count = await conn.fetchval("SELECT COUNT(*) FROM logs")
        rows = await conn.fetch("SELECT id, tenant, data->>'source' as source, timestamp FROM logs ORDER BY id DESC LIMIT 10")
        await conn.close()
    except Exception as e:
        print(f" Error: {e}")
        sys.exit(1)

    print(f" Total logs: {count}")
    print("\n Last 10 logs:")
    for r in rows:
        print(f"  id={r['id']} tenant={r['tenant']} source={r['source']} timestamp={r['timestamp']}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
