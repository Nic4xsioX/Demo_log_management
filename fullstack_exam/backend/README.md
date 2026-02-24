# Backend API (FastAPI)

API สำหรับ Log Management Demo

## Tech Stack
- FastAPI
- PostgreSQL + asyncpg
- JWT Auth (python-jose)
- passlib bcrypt

## Endpoints

| Method | Path | คำอธิบาย | Auth |
|--------|------|----------|------|
| POST | /api/auth/login | Login → JWT | - |
| GET | /api/logs | Search logs (tenant, time, source) | Bearer |
| GET | /api/dashboard/stats | Top IP/User/EventType | Bearer |
| POST | /api/admin/retention | ลบ log เก่า > N วัน (default 7) | Admin |
| GET | /api/alerts/rules | List alert rules | Bearer |
| GET | /api/alerts/firing | List recent alert firings | Bearer |
| POST | /api/alerts/check | Manual trigger alert check | Admin |

## Users (seed)

| username | password | tenant | role |
|----------|----------|--------|------|
| admin | admin123 | * (ทั้งหมด) | admin |
| viewer1 | viewer1123 | demoA | viewer |
| viewer2 | viewer2123 | demoB | viewer |

## การรัน
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Environment
- `DATABASE_URL` - PostgreSQL connection string
- `JWT_SECRET` - Secret สำหรับ JWT
