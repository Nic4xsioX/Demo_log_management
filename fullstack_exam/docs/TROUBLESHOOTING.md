# แก้ปัญหา (Troubleshooting)

## ปัญหา: database "logadmin" does not exist / 502 Bad Gateway

**สาเหตุ:** Backend หรือ Ingest เชื่อมต่อผิด database (ใช้ชื่อ "logadmin" แทน "logdb")

**วิธีแก้:**

### 1. ตรวจว่า container ได้ค่า DATABASE_URL อะไร

ใน PowerShell (โฟลเดอร์โปรเจกต์):

```powershell
docker compose exec backend env
```

ดูบรรทัด `DATABASE_URL` ต้องลงท้ายด้วย **`/logdb`** ไม่ใช่ `/logadmin`

### 2. บังคับหยุด แล้วสร้างใหม่ทั้งหมด

```powershell
docker compose down
docker compose build --no-cache backend ingest
docker compose up -d
```

รอ 1–2 นาที แล้วลอง Login อีกครั้ง

### 3. ตรวจว่า .env ไม่ได้ทำให้สับสน

ไฟล์ **.env ที่โฟลเดอร์โปรเจกต์** ใช้แค่สำหรับ `docker compose` แทนค่าในไฟล์ yml (เช่น `POSTGRES_USER`)  
**ไม่ต้อง** ใส่ `DATABASE_URL` ใน .env เพื่อให้ Docker ใช้ — ค่าเชื่อมต่อตั้งใน `docker-compose.yml` แล้ว

ถ้ามีบรรทัด `DATABASE_URL=...` ใน .env ให้ตรวจว่าเป็น `.../logdb` ไม่ใช่ `.../logadmin`

---

## สรุป: Backend URL ต้องใช้ของจริงไหม?

- **ใน Docker:** ไม่ต้องแก้เอง — ใช้ค่าจาก `docker-compose.yml` (ชี้ไปที่ `postgres:5432/logdb`)
- **ตอนรัน backend บนเครื่องโดยตรง (ไม่ใช้ Docker):** ต้องใช้ของจริง เช่น ใน `.env` ตั้ง `DATABASE_URL=postgresql://logadmin:logadmin123@localhost:5432/logdb` ให้ตรงกับ Postgres ที่รันอยู่
