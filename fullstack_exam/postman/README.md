# Postman Collection – Log Management Demo

## Import

1. เปิด Postman
2. Import → เลือกไฟล์ `Log-Management-Demo.postman_collection.json`

## Variables (Edit Collection → Variables)

| Variable | Default | คำอธิบาย |
|----------|---------|----------|
| INGEST_URL | http://localhost:8080 | Ingest service |
| API_URL | http://localhost:8000 | Backend API |
| TOKEN | (auto-set) | JWT จาก Login |

## ลำดับการทดสอบ

1. **Auth → Login (admin)** – รันก่อนเพื่อ set TOKEN
2. **Ingest → POST Ingest (single)** – ส่ง log เข้าระบบ
3. **Search / Logs → GET Logs** – ค้นหา log (ใช้ TOKEN)
4. **Search / Logs → GET Dashboard Stats**
5. **Search / Logs → GET Alerts (firing)**
