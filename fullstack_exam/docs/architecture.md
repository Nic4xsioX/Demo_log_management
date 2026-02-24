# สถาปัตยกรรมระบบ Log Management Demo

## 1. Tech Stack ที่เลือก

| Component | เทคโนโลยี | เหตุผล |
|-----------|-----------|--------|
| **Ingest** | Custom Python (asyncio) | ควบคุมการ parse/normalize ได้เต็มที่, รับ Syslog + HTTP ในตัวเดียว |
| **Storage** | PostgreSQL + JSONB + GIN | ค้นหาข้อความได้, ฟรี, รันง่ายบน Docker |
| **Backend API** | FastAPI (Python) | พัฒนาเร็ว, มี auth built-in, OpenAPI docs |
| **Frontend** | React + Vite | ใช้กันแพร่หลาย, chart libraries มาก |
| **Packaging** | Docker Compose | รันบนเครื่องเดียวได้, เหมาะกับโหมด Appliance |

---

## 2. แผนภาพสถาปัตยกรรมโดยรวม

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           ภายนอก (Sources)                                        │
├──────────┬──────────┬──────────┬──────────┬──────────┬──────────────────────────┤
│ Syslog   │ HTTP     │ AWS      │ M365     │ AD       │ API / Custom             │
│ UDP 514  │ POST     │ (batch)  │ (batch)  │ (batch)  │ (JSON)                   │
└────┬─────┴────┬─────┴────┬─────┴────┬─────┴────┬─────┴──────────┬───────────────┘
     │          │          │          │          │                │
     v          v          v          v          v                v
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           INGEST SERVICE                                          │
│  • Syslog listener (UDP 514)                                                      │
│  • HTTP POST /ingest                                                              │
│  • File batch parser (upload/API)                                                 │
│  • Normalize → Central Schema → Write to DB                                       │
└─────────────────────────────────────┬───────────────────────────────────────────┘
                                      │
                                      v
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        PostgreSQL (JSONB + GIN)                                   │
│  • Table: logs (id, tenant, @timestamp, normalized JSONB, raw)                    │
│  • Index: GIN on JSONB, B-tree on tenant, @timestamp                              │
│  • Retention: TTL / partition / cron ลบ > 7 วัน                                   │
└─────────────────────────────────────┬───────────────────────────────────────────┘
                                      │
                                      v
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           BACKEND API (FastAPI)                                   │
│  • POST /api/auth/login                                                           │
│  • POST /api/ingest (optional – ingest service รับหลัก)                            │
│  • GET /api/logs (search, filter: tenant, time, source)                           │
│  • GET /api/dashboard/stats (Top IP/User/EventType)                               │
│  • POST/GET /api/alerts (rules, firing)                                           │
│  • Auth: JWT, Role Admin/Viewer, Tenant จาก claim                                 │
└─────────────────────────────────────┬───────────────────────────────────────────┘
                                      │
                                      v
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React)                                           │
│  • Login → Dashboard (Top N, Timeline, Filters)                                   │
│  • Alerts page                                                                    │
│  • RBAC: Viewer เห็นเฉพาะ tenant ของตน                                            │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Data Flow

```
[Sources] → [Ingest] → Parse → Normalize (Schema กลาง) → [PostgreSQL]
                                                               ↑
                                                               │ Query
[User] → [Frontend] → [Backend API] ← JWT, tenant ←────────────┘
              ↑
        [Alert Engine] (check rules ต่อ log ใหม่, ส่ง webhook/email ถ้า match)
```

### รายละเอียด

1. **Ingest** รับ log จากหลายแหล่ง (Syslog, HTTP, file batch) แล้ว parse ให้เป็นโครงสร้าง
2. **Normalize** แปลงทุกชนิดให้ตรงกับ Schema กลาง (ดู `docs/schema.md`) ก่อนเขียนลง DB
3. **Storage** เก็บใน PostgreSQL แถวต่อแถว พร้อม JSONB สำหรับ full-text search (GIN)
4. **Backend** ให้ API ค้นหาและสถิติ, เช็ค JWT และ tenant
5. **Frontend** เรียก API แสดงผล; Viewer เห็นเฉพาะ tenant ที่ตัวเองมีสิทธิ์
6. **Alert** ตรวจ log ใหม่ตามกฎ (เช่น failed login ซ้ำจาก IP เดียวใน 5 นาที) → แจ้งเตือนทาง UI/Webhook/Email

---

## 4. Tenant Model

- **Tenant** = ลูกค้า/องค์กร แยกข้อมูลด้วยฟิลด์ `tenant` ในทุก log
- **User** ผูกกับ tenant หนึ่งหรือหลาย tenant
- **RBAC**
  - **Admin**: เห็นทุก tenant (หรือ tenant ที่กำหนด)
  - **Viewer**: เห็นเฉพาะ tenant ของตนเท่านั้น
- Tenant ระบุจาก:
  - **Log**: ฟิลด์ `tenant` ใน payload (Syslog/API) หรือจาก header `X-Tenant-ID`
  - **User**: claim `tenant` ใน JWT หลัง login

---

## 5. โหมด Deployment

| โหมด | คำอธิบาย | วิธีการ |
|------|----------|---------|
| **Appliance** | รันบนเครื่องเดียว/VM | `docker-compose up` รันทุก service |
| **SaaS** | รันบน Cloud มี URL | Deploy บน VM/Container (AWS/GCP/Azure) เปิด HTTPS (self-signed หรือ Let's Encrypt) |

---

## 6. พอร์ตที่ใช้

| Service | พอร์ต | โปรโตคอล |
|---------|-------|----------|
| Ingest (Syslog) | 514 | UDP |
| Ingest (HTTP) | 8080 | HTTP |
| Backend API | 8000 | HTTP |
| Frontend | 3000 | HTTP |
| PostgreSQL | 5432 | TCP (internal) |

SaaS: เปิด 443 (HTTPS) ผ่าน reverse proxy (nginx/traefik) ไปยัง backend + frontend.
