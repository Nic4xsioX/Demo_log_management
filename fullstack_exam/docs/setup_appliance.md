# Setup Appliance Mode

โหมด Appliance = รันบนเครื่องเดียวหรือ VM เดียว ด้วย Docker Compose

## ข้อกำหนดฮาร์ดแวร์ขั้นต่ำ

- Ubuntu 22.04+ (หรือ Windows/macOS ที่มี Docker)
- 4 vCPU
- 8 GB RAM
- 40 GB Disk
- พอร์ตที่ต้องเปิด: **80** (HTTP Frontend), **514/udp** (Syslog), **8080** (HTTP Ingest), **8000** (Backend API), **5432** (PostgreSQL)

---

## ขั้นตอนติดตั้ง (1–3 คำสั่ง)

### ขั้นที่ 1: ติดตั้ง Docker และ Docker Compose

**Ubuntu/Debian:**
```bash
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Logout และ Login ใหม่
```

ตรวจสอบ:
```bash
docker --version
docker compose version
```

### ขั้นที่ 2: Clone หรือ Copy โปรเจกต์

```bash
cd /path/to/fullstack_exam
```

### ขั้นที่ 3: รันระบบ

```bash
# คัดลอก config (ครั้งแรก)
cp .env.example .env

# รัน (1 คำสั่ง)
docker compose up -d

# หรือใช้ Makefile
make up
```

รอ 30–60 วินาที ให้ services ขึ้นครบ จากนั้นตรวจสอบ:

```bash
docker compose ps
```

---

## การเข้าใช้งาน

| URL | บริการ |
|-----|--------|
| http://localhost | Frontend (Dashboard) |
| http://localhost:8000 | Backend API |
| http://localhost:8080 | Ingest HTTP (POST /ingest) |
| UDP 514 | Syslog |

**Login:**
- Admin: `admin` / `admin123`
- Viewer demoA: `viewer1` / `viewer1123`
- Viewer demoB: `viewer2` / `viewer2123`

---

## ทดสอบตาม Acceptance Checklist

### 1. ส่ง Syslog แล้วเห็นใน UI ภายใน 1 นาที

```bash
python samples/send_syslog.py
# หรือ (Linux/macOS)
bash samples/send_syslog.sh localhost 514
```

เข้าหน้า Dashboard → ตาราง Timeline จะแสดง log ที่ส่ง

### 2. POST /ingest ด้วย JSON แล้วค้นหาได้

```bash
pip install -r samples/requirements.txt
python samples/post_logs.py
```

เข้าหน้า Dashboard → ตาราง Timeline จะแสดง log จาก api, crowdstrike, aws, m365, ad

### 3. อัปโหลด/ชี้ไฟล์ sample AWS/M365/AD

ไฟล์ตัวอย่างอยู่ใน `/samples/`:
- `sample_aws.json`, `sample_m365.json`, `sample_ad.json`

ยิงผ่าน API:
```bash
curl -X POST http://localhost:8080/ingest \
  -H "Content-Type: application/json" \
  -d @samples/sample_aws.json
```

### 4. Dashboard: Top N, Timeline, Filter

- Login → Dashboard
- ตรวจสอบ Top IP, Top User, Top Event Type
- Filter: Source, Start time, End time, Limit

### 5. Alert rule และแจ้งเตือน

- เข้าหน้า **Alerts**
- กฎ default: "Failed Login Same IP 5min"
- ยิง log `app_login_failed` จาก IP เดิม 2 ครั้งขึ้นไป → รอ ~1 นาที → จะเห็น firing ในหน้า Alerts

### 6. RBAC: Viewer เห็นเฉพาะ tenant ของตน

- Login เป็น `viewer1` (tenant demoA)
- Dashboard แสดงเฉพาะ log ของ tenant demoA
- Login เป็น `viewer2` (tenant demoB) → เห็นเฉพาะ demoB

---

## คำสั่งเพิ่มเติม

| คำสั่ง | คำอธิบาย |
|--------|----------|
| `make up` | รัน services |
| `make down` | หยุดและลบ containers |
| `make build` | Build images ใหม่ |
| `make logs` | ดู logs แบบ follow |
| `make seed` | ยิง sample logs (ต้องรัน up ก่อน) |

---

## แก้ปัญหา

**พอร์ต 80 ถูกใช้งานหรือต้องการสิทธิ์ Admin (Windows)**
- แก้ใน `docker-compose.yml`: `frontend` ports เป็น `"3000:80"` แล้วเข้า http://localhost:3000

**Syslog (514) ต้องสิทธิ์ root บางระบบ**
- Linux: `sudo docker compose up -d`
- หรือเปลี่ยนพอร์ตใน `.env`: `SYSLOG_PORT=1514` และแก้ ingest ให้รับ 1514

**Frontend ไม่เห็น API**
- ตรวจสอบว่า backend รันอยู่: `curl http://localhost:8000/health`
- Frontend ใช้ same-origin proxy ใน nginx → `/api` จะถูก proxy ไป backend อัตโนมัติ
