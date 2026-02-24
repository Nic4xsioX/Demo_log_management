# วิธีทดสอบระบบทั้งหมด

คู่มือทดสอบครบทุกฟีเจอร์และ Acceptance Checklist

---

## สิ่งที่ต้องเตรียมก่อนทดสอบ

1. **รันระบบ**

   เปิด terminal ในโฟลเดอร์โปรเจกต์ (`fullstack_exam`) แล้วรัน:
   ```bash
   cp .env.example .env
   docker compose up -d
   ```
   ถ้าอยู่โฟลเดอร์อื่น ให้ cd เข้าโปรเจกต์ก่อน:
   ```powershell
   cd "C:\Users\wanGo\Desktop\Project after high\fullstack_exam"
   ```
   แล้วค่อยรัน `cp .env.example .env` และ `docker compose up -d`

   รอ 1–2 นาที ให้ทุก service ขึ้น (ตรวจด้วย `docker compose ps`)

   > **Windows:** ถ้า `docker compose` ไม่รู้จัก ลองใช้ `docker-compose` (มีขีด)

2. **ติดตั้ง dependencies สำหรับสคริปต์ทดสอบ**
   ```bash
   pip install -r samples/requirements.txt
   pip install -r tests/requirements.txt
   ```

---

## 1. ทดสอบ Ingest

### 1.1 Syslog (UDP 514)

**Windows:**
```powershell
python samples/send_syslog.py
```

**Linux/macOS:**
```bash
bash samples/send_syslog.sh localhost 514
```

**ตรวจผล:** ควรไม่มี error และในระบบจะมี log แหล่ง firewall/network (ดูได้ในข้อ 3)

### 1.2 HTTP POST /ingest

```bash
python samples/post_logs.py --url http://localhost:8080/ingest
```

**ตรวจผล:** ขึ้น "OK" แต่ละ sample และ "Ingested N logs"

**ทดสอบด้วย curl (ตัวเลือก):**
```bash
curl -X POST http://localhost:8080/ingest -H "Content-Type: application/json" -d "{\"tenant\":\"demoA\",\"source\":\"api\",\"event_type\":\"test\",\"ip\":\"1.2.3.4\",\"@timestamp\":\"2025-08-20T12:00:00Z\"}"
```

### 1.3 ตรวจว่า log เข้า DB

```bash
python samples/verify_logs.py
```

**ตรวจผล:** แสดง Total logs > 0 และรายการ log ล่าสุด

---

## 2. ทดสอบ Backend API (Auth + Search)

### 2.1 Login

```bash
curl -X POST http://localhost:8000/api/auth/login -H "Content-Type: application/json" -d "{\"username\":\"admin\",\"password\":\"admin123\"}"
```

**ตรวจผล:** ได้ JSON มี `access_token`, `username`, `role`, `tenant`

### 2.2 Search logs (ต้องใช้ token)

```bash
# ใส่ TOKEN จากขั้น 2.1
curl -H "Authorization: Bearer TOKEN" "http://localhost:8000/api/logs?limit=10"
```

**ตรวจผล:** ได้ `logs` (array) และ `total`

### 2.3 Dashboard stats

```bash
curl -H "Authorization: Bearer TOKEN" "http://localhost:8000/api/dashboard/stats"
```

**ตรวจผล:** ได้ `top_ip`, `top_user`, `top_event`

### 2.4 รันชุด test Backend

```bash
python -m pytest tests/test_backend_api.py -v
```

**ตรวจผล:** ทุก test ผ่าน (login, search ต้อง auth, search with token, viewer เห็นเฉพาะ demoA)

---

## 3. ทดสอบ Frontend (Dashboard + Filter)

1. เปิดเบราว์เซอร์ → **http://localhost** (หรือ http://localhost:3000 ถ้าเปลี่ยนพอร์ต)

2. **Login**
   - Username: `admin` / Password: `admin123`
   - ตรวจว่าเข้าหน้า Dashboard ได้

3. **Dashboard**
   - มีการแสดง **Top IP**, **Top User**, **Top Event Type**
   - มี **ตาราง Timeline** (Recent Logs) และมีแถวจาก log ที่ยิงในข้อ 1

4. **Filter**
   - เลือก Source = `api` → ตารางกรองเหลือ source api
   - กำหนด Start time / End time → ตารางกรองตามเวลา
   - เปลี่ยน Limit → จำนวนแถวเปลี่ยน

5. **Logout** แล้วลอง login เป็น **viewer1** / **viewer1123**
   - ตรวจว่าเห็นเฉพาะ log ที่ tenant = demoA

---

## 4. ทดสอบ Alerts

### 4.1 ดู Rules และ Firings

1. Login เป็น admin
2. ไปเมนู **Alerts**
3. **ตรวจผล:** เห็น rule "Failed Login Same IP 5min"

### 4.2 ให้ rule ทำงาน (trigger firing)

ยิง log ล็อกอินล้มเหลวจาก **IP เดียวกัน** อย่างน้อย 2 ครั้ง:

```bash
# ส่ง 2 ครั้งจาก IP เดียว (203.0.113.99)
curl -X POST http://localhost:8080/ingest -H "Content-Type: application/json" -d "{\"tenant\":\"demoA\",\"source\":\"api\",\"event_type\":\"app_login_failed\",\"user\":\"u1\",\"ip\":\"203.0.113.99\",\"@timestamp\":\"2025-08-20T12:00:00Z\"}"
curl -X POST http://localhost:8080/ingest -H "Content-Type: application/json" -d "{\"tenant\":\"demoA\",\"source\":\"api\",\"event_type\":\"app_login_failed\",\"user\":\"u2\",\"ip\":\"203.0.113.99\",\"@timestamp\":\"2025-08-20T12:01:00Z\"}"
```

รอประมาณ 1 นาที (background ตรวจทุก 60 วินาที) แล้ว refresh หน้า Alerts

**ตรวจผล:** มีรายการ firing เช่น "Failed login 2x from IP 203.0.113.99 within 5 min"

---

## 5. ทดสอบ RBAC (Viewer เห็นเฉพาะ tenant)

1. Login เป็น **viewer1** / **viewer1123**
2. เปิด Dashboard และตาราง log
3. **ตรวจผล:** ทุกแถวมี `tenant` = demoA เท่านั้น
4. Login เป็น **viewer2** / **viewer2123**
5. **ตรวจผล:** ทุกแถวมี `tenant` = demoB เท่านั้น
6. Login กลับเป็น **admin** → ควรเห็นหลาย tenant

---

## 6. ทดสอบ Retention (Admin)

```bash
# ต้องใช้ token ของ admin
curl -X POST "http://localhost:8000/api/admin/retention?days=7" -H "Authorization: Bearer TOKEN"
```

**ตรวจผล:** ได้ JSON มี `deleted` และ `retention_days`

ลองเรียกด้วย token ของ **viewer1** → ควรได้ 403 Forbidden

---

## 7. ทดสอบ Ingest ด้วยไฟล์ sample (AWS/M365/AD)

```bash
curl -X POST http://localhost:8080/ingest -H "Content-Type: application/json" -d @samples/sample_aws.json
curl -X POST http://localhost:8080/ingest -H "Content-Type: application/json" -d @samples/sample_m365.json
curl -X POST http://localhost:8080/ingest -H "Content-Type: application/json" -d @samples/sample_ad.json
```

**ตรวจผล:** ใน Dashboard หรือ GET /api/logs มี log ที่ source = aws, m365, ad และฟิลด์ถูก normalize (เช่น cloud.service, event_type)

---

## 8. ทดสอบโหมด SaaS (HTTPS)

1. สร้าง self-signed cert:
   ```bash
   ./scripts/gen-cert.sh 127.0.0.1
   ```
2. รันโหมด SaaS:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.saas.yml up -d
   ```
3. เปิดเบราว์เซอร์ → **https://127.0.0.1** (หรือ IP ของ VM)
4. ยอมรับคำเตือน self-signed (Advanced → Proceed)
5. **ตรวจผล:** Login และใช้ Dashboard ได้ปกติผ่าน HTTPS

---

## 9. รันชุด Test อัตโนมัติทั้งหมด

```bash
# ต้องรันระบบก่อน
docker compose up -d postgres ingest backend

# รัน tests
make test
# หรือ
pip install pytest requests
python -m pytest tests/ -v
```

**ตรวจผล:**
- `test_backend_api.py`: login, 401 without token, search with token, viewer tenant
- `test_ingest_api.py`: health, POST single, POST batch, invalid JSON 400

### รันทดสอบข้อ 5–10 แบบอัตโนมัติ (สคริปต์เดียว)

```bash
# ต้องรันระบบก่อน (postgres, ingest, backend)
docker compose up -d postgres ingest backend

pip install requests
python tests/run_acceptance_5_to_10.py
```

สคริปต์จะทดสอบ: **5** RBAC, **6** Retention, **7** Ingest samples, **8** SaaS (SKIP ถ้าไม่รัน), **9** pytest (SKIP ถ้าไม่มี pytest), **10** สรุป checklist

---

## 10. สรุป Checklist (ตามข้อสอบ)

| รายการ | วิธีตรวจ |
|--------|----------|
| เปิดระบบ Appliance ตามเอกสาร (1 คำสั่งหรือไม่กี่ขั้น) | `cp .env.example .env` แล้ว `docker compose up -d` |
| ส่ง Syslog แล้วเห็นใน UI ภายใน 1 นาที | send_syslog.py → เปิด Dashboard ดูตาราง |
| POST /ingest ด้วย JSON แล้วค้นหาได้ | post_logs.py → Dashboard หรือ GET /api/logs |
| อัปโหลด/ชี้ไฟล์ sample AWS/M365/AD แล้ว normalize ได้ | curl -d @samples/sample_aws.json ... → ดูใน Dashboard/API |
| Dashboard แสดง Top N, Timeline, Filter ทำงาน | เปิด Dashboard ลอง Filter ตาม source/time |
| Alert rule ตัวอย่างและเห็นการแจ้งเตือน | ยิง failed login ซ้ำจาก IP เดียว → ดูหน้า Alerts |
| RBAC: Viewer เห็นเฉพาะ tenant ของตน | Login viewer1 → ตรวจว่าเห็นเฉพาะ demoA |
| โหมด SaaS เข้าใช้งานผ่าน HTTPS ได้ | gen-cert + saas compose → เข้า https://... |

---

## แก้ปัญหาเบื้องต้น

- **Frontend ไม่โหลด / API 404:** ตรวจว่า backend และ frontend รันอยู่ (`docker compose ps`) และพอร์ต 80, 8000 ไม่ถูกบล็อก
- **Login ไม่ได้:** ตรวจ username/password (admin/admin123, viewer1/viewer1123)
- **ไม่มี log ใน Dashboard:** รัน `python samples/post_logs.py` และ refresh
- **Alert ไม่ firing:** ตรวจว่ายิง log event_type = app_login_failed หรือ LogonFailed จาก IP เดียวกัน ≥ 2 ครั้ง และรอ ~1 นาที
- **Retention ได้ 500:** ให้ rebuild backend แล้วรันใหม่ (`docker compose up -d --build backend`) เพราะ endpoint ใช้ `make_interval` ใน SQL
- **Backend crash ตอน startup (passlib / bcrypt / password 72 bytes):** โค้ดใช้ bcrypt โดยตรงแล้ว ไม่มี passlib — ถ้ายัง error แปลว่า image เก่า ให้ build ใหม่แบบไม่ใช้ cache: `docker compose build --no-cache backend` แล้ว `docker compose up -d backend`
