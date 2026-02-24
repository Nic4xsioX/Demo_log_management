# ตารางทำข้อสอบ Log Management – 6 วัน

กำหนดส่งภายใน 6 วัน | ทำตามลำดับเพื่อไม่ติด dependency

---

## วันที่ 1: พื้นฐาน + สถาปัตยกรรม + Schema

**เป้าหมาย:** โครงโปรเจกต์ชัดเจน, เลือก Tech Stack แล้ว, มีเอกสารสถาปัตยกรรมและ Schema กลาง

| ลำดับ | งาน | รายละเอียดย่อ |
|-------|-----|----------------|
| 1 | สร้างโครงโปรเจกต์ | โฟลเดอร์ `backend/`, `frontend/`, `ingest/`, `docs/`, `samples/`, `tests/` |
| 2 | เลือก Tech Stack | ตัดสินใจ: Backend (FastAPI/Express/NestJS), DB (Postgres+JSONB / OpenSearch), Frontend (React/Vue), Ingest (Vector/Custom) |
| 3 | เขียน `/docs/architecture.md` | แผนภาพ (ASCII/Mermaid) + อธิบาย Data flow, Tenant model, แต่ละ component |
| 4 | ออกแบบ Schema กลาง | กำหนดฟิลด์ให้ตรงกับข้อสอบ (เช่น @timestamp, tenant, source, event_type, src_ip, …) และเก็บเป็น doc หรือ type/interface |
| 5 | เริ่ม `docker-compose.yml` | ประกาศ services ที่จะใช้ (db, backend, frontend, ingest) ไม่ต้องรันได้ครบวันนี้ |

**ส่งท้ายวัน 1:** มี repo โครงชัด + architecture.md + schema กลาง

---

## วันที่ 2: Ingestion + Normalization + Storage

**เป้าหมาย:** รับ log ได้อย่างน้อย 2 โปรโตคอล (Syslog + HTTP) และ normalize เข้า Schema กลางแล้วเก็บลง DB/Index

| ลำดับ | งาน | รายละเอียดย่อ |
|-------|-----|----------------|
| 1 | Ingest – Syslog | รับ UDP/TCP 514 (หรือ HTTP) แล้ว parse เป็นโครงสร้าง (ใช้ Vector / Fluent Bit / หรือ custom ตัวเล็ก) |
| 2 | Ingest – HTTP POST | Endpoint เช่น `POST /ingest` รับ JSON (ตามตัวอย่างข้อสอบ) |
| 3 | Parser + Normalizer | แปลง Syslog, API JSON, และเตรียมสำหรับ batch file (AWS/M365/AD) → ออกเป็น Schema กลาง |
| 4 | Storage | ตั้ง DB/Engine (Postgres+JSONB+GIN หรือ OpenSearch) สร้าง table/index ตาม schema, เขียน normalized log |
| 5 | ไฟล์ตัวอย่าง + สคริปต์ | `/samples/` มีไฟล์ log ตัวอย่าง; สคริปต์ `send_syslog.sh`, `post_logs.py` สำหรับยิงทดสอบ |

**ส่งท้ายวัน 2:** ยิง Syslog + POST JSON แล้วเห็นข้อมูลใน storage (ตรวจด้วย query/API หรือ CLI)

---

## วันที่ 3: Backend API + Auth + Multi-tenant + Retention

**เป้าหมาย:** มี API ค้นหา + Auth 2 บทบาท (Admin/Viewer) + แยก tenant + Retention 7 วัน

| ลำดับ | งาน | รายละเอียดย่อ |
|-------|-----|----------------|
| 1 | Backend API – Search/Query | Endpoint ค้นหา log (filter: tenant, ช่วงเวลา, source, keyword) ใช้จาก storage ที่สร้างไว้ |
| 2 | AuthN | Login (JWT หรือ session), เก็บ user + role (Admin/Viewer) |
| 3 | AuthZ + Tenant | แต่ละ request รู้ tenant (จาก token claim หรือ header); Viewer เห็นเฉพาะ tenant ของตน, Admin เห็นได้ทั้งหมด |
| 4 | Retention 7 วัน | ลบหรือ rollover/partition ข้อมูลเก่ากว่า 7 วัน (cron job หรือ TTL ใน DB) |
| 5 | `.env.example` + สคริปต์รัน | ตัวแปรที่ต้องตั้ง (DB URL, JWT secret, ports); Makefile หรือ `run.sh` สำหรับรันเครื่องเดียว |

**ส่งท้ายวัน 3:** เรียก API search ได้ และทดสอบว่า Viewer เห็นแค่ tenant ตัวเอง

---

## วันที่ 4: Dashboard + Alert

**เป้าหมาย:** UI แสดงสรุป (Top N, Timeline, Filter) + Alert อย่างน้อย 1 กฎ + แจ้งเตือน (UI/Webhook/Email)

| ลำดับ | งาน | รายละเอียดย่อ |
|-------|-----|----------------|
| 1 | หน้า Login | เชื่อมกับ Backend Auth |
| 2 | Dashboard – ข้อมูลหลัก | Top IP / Top User / Top EventType (จาก API ที่มีอยู่) |
| 3 | Timeline + Filter | แสดงเหตุการณ์ตามเวลา; filter ตามช่วงเวลา, tenant, source |
| 4 | Alert Rule อย่างน้อย 1 แบบ | ตัวอย่าง: ล็อกอินล้มเหลวซ้ำจาก IP เดิมภายใน 5 นาที |
| 5 | แจ้งเตือน | แสดงในหน้า Alert ใน UI และ/หรือ ส่ง Webhook/Email (อย่างใดอย่างหนึ่งให้ทำงานได้) |

**ส่งท้ายวัน 4:** เข้า Dashboard ได้, เห็นกราฟ/ตาราง/ฟิลเตอร์, สร้าง rule แล้วเห็นการแจ้งเตือน

---

## วันที่ 5: Deployment (Appliance + SaaS) + TLS

**เป้าหมาย:** รันครบด้วย Docker Compose (Appliance) และมีวิธี deploy SaaS + HTTPS

| ลำดับ | งาน | รายละเอียดย่อ |
|-------|-----|----------------|
| 1 | Docker Compose ให้ครบ | รัน ingest + backend + frontend + DB ในเครื่องเดียว; เปิดพอร์ต 80/443/514 ตามที่ใช้ |
| 2 | เอกสาร Appliance | `/docs/setup_appliance.md` – ขั้นตอนติดตั้งละเอียด (1 คำสั่งหรือไม่กี่ขั้น) |
| 3 | เอกสาร SaaS | `/docs/setup_saas.md` – วิธี deploy บน cloud (VM/Container) และได้ URL |
| 4 | TLS (โหมด SaaS) | เปิด HTTPS (self-signed ได้) และอธิบายขั้นตอนใน setup_saas.md |
| 5 | ทดสอบตาม Acceptance | เปิดระบบตาม doc → ส่ง Syslog → POST /ingest → ดูใน UI → ทดสอบ RBAC (Viewer เห็นเฉพาะ tenant) |

**ส่งท้ายวัน 5:** กรรมการเปิดตามเอกสารแล้วทดสอบครบ checklist ได้

---

## วันที่ 6: Tests + ส่งมอบ + Demo Video

**เป้าหมาย:** มี tests อย่างน้อย 2–3 เคส, เอกสารและ repo สมบูรณ์, พร้อมอัด Demo Video

| ลำดับ | งาน | รายละเอียดย่อ |
|-------|-----|----------------|
| 1 | Tests | `/tests/` อย่างน้อย 2–3 เคส (เช่น unit API ingest, search with tenant, หรือ integration สั้นๆ) |
| 2 | Postman/Insomnia | Collection สำหรับ ingest + search (ถ้ามีเวลา) |
| 3 | README แต่ละส่วน | backend/, frontend/, ingest/ อ่านแล้วรันตามได้ |
| 4 | ทวน Deliverables | ตรวจว่า repo มี docs, docker-compose, .env.example, samples, tests ครบ |
| 5 | อัด Demo Video 30 นาที | อธิบายสถาปัตยกรรม + เดโม ingest → search → dashboard → alert (คุณทำส่วนนี้เอง) |
| 6 | เตรียม URL/OVA | ถ้าเป็น SaaS เตรียม URL; ถ้าเป็น Appliance เตรียม OVA หรือวิธี spin-up |

**ส่งท้ายวัน 6:** ส่ง repo + video + URL/OVA ตามที่ข้อสอบกำหนด

---

## สรุปภาพรวม 6 วัน

| วัน | ธีมหลัก | ผลลัพธ์สำคัญ |
|-----|----------|----------------|
| 1 | พื้นฐาน + สถาปัตยกรรม | โครงโปรเจกต์, architecture.md, schema กลาง |
| 2 | Ingest + Normalize + Storage | Syslog + HTTP ingest ได้, เก็บเป็น schema กลาง |
| 3 | API + Auth + Tenant + Retention | Search API, 2 roles, แยก tenant, เก็บ 7 วัน |
| 4 | Dashboard + Alert | UI สรุป + Timeline + Filter + 1 alert rule + แจ้งเตือน |
| 5 | Deployment + TLS | Docker Compose ครบ, setup_appliance/saas.md, HTTPS |
| 6 | Tests + ส่งมอบ + Video | tests 2–3 เคส, Postman, README, อัด Demo 30 นาที |

---

## เคล็ดลับ

- **วัน 1–2 เป็นหัวใจ:** ถ้า ingest + schema + storage ตรงกับข้อสอบ วันที่ 3–4 จะไปเร็ว
- **ถ้าล้าหลัง:** ลด Nice-to-have (multi-tenant แยก index, enrichment, CI/CD) แล้วโฟกัส Must-have ก่อน
- **Demo Video:** เขียนสคริปต์สั้นๆ ว่าจะพูดอะไร (สถาปัตยกรรม → เดโม ingest → search → dashboard → alert) จะอัดเร็วขึ้น

ถ้าต้องการให้ช่วยลงมือสร้างไฟล์จริง (เช่น โครงโฟลเดอร์, architecture.md แบบมี Mermaid, หรือ skeleton backend/ingest) บอกวันและงานที่อยากเริ่มก่อนได้เลย
