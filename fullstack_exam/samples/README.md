# Samples – Log ตัวอย่างและสคริปต์ยิง

## ไฟล์ Log ตัวอย่าง

| ไฟล์ | แหล่งข้อมูล |
|------|-------------|
| sample_firewall.log | Firewall / Syslog |
| sample_network.log | Network (Router Syslog) |
| sample_api.json | HTTP API (app_login_failed) |
| sample_crowdstrike.json | CrowdStrike (malware_detected) |
| sample_aws.json | AWS CloudTrail (CreateUser) |
| sample_m365.json | Microsoft 365 (UserLoggedIn) |
| sample_ad.json | Microsoft AD (LogonFailed 4625) |

## สคริปต์ยิง

### Syslog (UDP 514)

**Linux/macOS:**
```bash
./send_syslog.sh localhost 514
```

**Windows / ทุก platform:**
```bash
python send_syslog.py
python send_syslog.py --host localhost --port 514
```

### HTTP POST /ingest

**Python (แนะนำ):**
```bash
pip install -r samples/requirements.txt
python post_logs.py
python post_logs.py --url http://localhost:8080/ingest --count 2
```

**Windows PowerShell (ถ้าใช้ curl แล้ว error ให้ใช้วิธีนี้):**
```powershell
.\samples\ingest-demo.ps1
```
สคริปต์นี้ใช้เวลา "ตอนนี้" และ "1 นาทีที่แล้ว" เพื่อให้กฎ Alert (ล็อกอินล้มเหลวซ้ำจาก IP เดิมภายใน 5 นาที) ตรวจจับได้ — หลังรันแล้วไปหน้า Alerts แล้วกด **Check now** (ต้องล็อกอินเป็น admin) เพื่อให้มี Firing แสดง
หรือใช้ `curl.exe` กับ JSON จากตัวแปร (ไม่ต้อง escape ในคำสั่ง):
```powershell
$json = '{"tenant":"demoA","source":"api","event_type":"app_login_failed","user":"u1","ip":"203.0.113.99","@timestamp":"2025-08-20T12:00:00Z"}'
curl.exe -X POST http://localhost:8080/ingest -H "Content-Type: application/json" -d $json
```

## เงื่อนไขการรัน

- Ingest service ต้องรันอยู่ (พอร์ต 514 UDP, 8080 HTTP)
- รัน `docker-compose up -d` หรือรัน ingest service โดยตรง
