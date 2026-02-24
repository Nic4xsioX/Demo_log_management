# Log Management Demo

Demo ระบบ Log Management สำหรับ Full-Stack Intern Exam

## โครงสร้างโปรเจกต์

```
├── backend/      # FastAPI Backend API
├── frontend/     # React Frontend
├── ingest/       # Ingest Service (Syslog + HTTP)
├── docs/         # เอกสาร (architecture, schema, setup)
├── samples/      # ไฟล์ log ตัวอย่าง + สคริปต์ยิง
├── scripts/      # สคริปต์ช่วยเหลือ (gen-cert สำหรับ HTTPS)
├── tests/        # Tests (pytest)
├── postman/      # Postman collection
├── docker-compose.yml
├── docker-compose.saas.yml   # SaaS mode + HTTPS
├── nginx-saas.conf
├── .env.example
└── Makefile
```

## การรัน (Appliance mode)

```bash
cp .env.example .env
make up
# หรือ
docker compose up -d
```

เข้าหน้า: **http://localhost** | Backend: http://localhost:8000 | Ingest: http://localhost:8080

## การรัน (SaaS mode – HTTPS)

```bash
./scripts/gen-cert.sh YOUR_VM_IP
docker compose -f docker-compose.yml -f docker-compose.saas.yml up -d
```

เข้าหน้า: **https://YOUR_VM_IP**

## Tests

```bash
docker compose up -d postgres ingest backend
pip install -r tests/requirements.txt
python -m pytest tests/ -v
```

## Postman Collection

Import `postman/Log-Management-Demo.postman_collection.json` ใน Postman สำหรับ Ingest + Search API

## เอกสาร

- [Architecture](docs/architecture.md)
- [Schema](docs/schema.md)
- [Setup Appliance](docs/setup_appliance.md)
- [Setup SaaS](docs/setup_saas.md)
- [Delivery Checklist](docs/DELIVERY_CHECKLIST.md)
- [Demo Video Script (30 นาที)](docs/DEMO_VIDEO_SCRIPT.md)
- [วิธีทดสอบระบบทั้งหมด](docs/TESTING_GUIDE.md)
