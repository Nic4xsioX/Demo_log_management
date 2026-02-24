# Delivery Checklist – ส่งมอบ Log Management Demo

ตรวจสอบก่อนส่งตามข้อกำหนดข้อสอบ

---

## 1. Git Repository

- [ ] `/docs/architecture.md` – แผนภาพ + อธิบาย data flow / tenant model
- [ ] `/docs/schema.md` – Schema กลาง
- [ ] `/docs/setup_appliance.md` – ขั้นตอนติดตั้ง Appliance ละเอียด
- [ ] `/docs/setup_saas.md` – ขั้นตอนติดตั้ง SaaS + TLS
- [ ] `docker-compose.yml` – Appliance mode
- [ ] `docker-compose.saas.yml` – SaaS mode + HTTPS
- [ ] `.env.example` – ค่าที่ต้องตั้ง
- [ ] `Makefile` และ/หรือ `run.sh` / `run.ps1`
- [ ] `/samples/` – ไฟล์ log ตัวอย่าง + send_syslog.sh, post_logs.py
- [ ] `/backend/`, `/frontend/`, `/ingest/` – โค้ดพร้อม README
- [ ] `/tests/` – อย่างน้อย 2–3 เคส

---

## 2. Tests

```bash
# รันก่อน
docker compose up -d postgres ingest backend

# รัน tests
pip install -r tests/requirements.txt
python -m pytest tests/ -v
```

- [ ] test_backend_api.py (login, search, RBAC)
- [ ] test_ingest_api.py (POST /ingest, health)

---

## 3. Postman / Insomnia Collection

- [ ] `/postman/Log-Management-Demo.postman_collection.json`
- Import ใน Postman → รัน Login ก่อน → ตามด้วย GET Logs, GET Stats

---

## 4. Demo Video 30 นาที

- [ ] ใช้สคริปต์จาก [DEMO_VIDEO_SCRIPT.md](DEMO_VIDEO_SCRIPT.md)
- [ ] อธิบายสถาปัตยกรรม
- [ ] เดโม: Ingest → Search → Dashboard → Alert
- [ ] ระบุ URL หรือวิธี Spin-up

---

## 5. URL / OVA

- [ ] **SaaS:** URL เดโม (https://…)
- [ ] **Appliance:** OVA หรือขั้นตอน Spin-up VM

---

## 6. วิธีทดสอบระบบ

ดูรายละเอียดครบใน [TESTING_GUIDE.md](TESTING_GUIDE.md)

## 7. Acceptance Checklist (กรรมการจะทดสอบ)

- [ ] เปิดระบบ Appliance ตามเอกสาร (1 คำสั่งหรือไม่กี่ขั้น)
- [ ] ส่ง Syslog แล้วเห็นใน UI ภายใน 1 นาที
- [ ] POST /ingest ด้วย JSON แล้วค้นหาได้
- [ ] อัปโหลด/ชี้ไฟล์ sample AWS/M365/AD แล้ว normalize ได้
- [ ] Dashboard แสดง Top N, Timeline, Filter ทำงาน
- [ ] Alert rule ตัวอย่างและเห็นการแจ้งเตือน
- [ ] RBAC: Viewer เห็นเฉพาะ tenant ของตน
- [ ] SaaS เข้าใช้งานผ่าน HTTPS ได้
