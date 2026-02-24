# Ingest Service (Python)

รับ log จากหลายแหล่ง แล้ว normalize เข้า Schema กลาง ก่อนเก็บลง PostgreSQL

## Tech Stack
- Python 3.11+
- asyncio (Syslog UDP, HTTP server)
- asyncpg / SQLAlchemy

## โปรโตคอลที่รองรับ
1. **Syslog** - UDP 514
2. **HTTP POST** - `/ingest` รับ JSON
3. **File batch** - อัปโหลดผ่าน API (วัน 2+)

## การรัน
```bash
cd ingest
pip install -r requirements.txt
python main.py
```

## Environment
- `DATABASE_URL` - PostgreSQL connection string
- `SYSLOG_PORT` - พอร์ต Syslog (default 514)
- `HTTP_INGEST_PORT` - พอร์ต HTTP (default 8080)
