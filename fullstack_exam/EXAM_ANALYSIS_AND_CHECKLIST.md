# การวิเคราะห์ข้อสอบ Full-Stack Intern – Demo ระบบ Log Management

## 1. สรุปภาพรวม

| รายการ | รายละเอียด |
|--------|-------------|
| **ชื่องาน** | Demo ระบบ Log Management |
| **รูปแบบ** | ทำเดี่ยว |
| **กำหนดส่ง** | ภายใน 10 วัน หลังจากเห็น Assignment |
| **Tech Stack** | เลือกเองได้ (แนะนำ Open Source / Cloud Native) |

---

## 2. วัตถุประสงค์หลัก (ที่กรรมการประเมิน)

1. **Full-Stack**: สถาปัตยกรรม, Backend/API, Frontend/UI, Data Pipeline, DevOps/Deployment  
2. **การจัดการ Log/Event**: รับจากหลายแหล่ง → Normalize → Index → Search → Visualize → Alert  
3. **ความปลอดภัย**: AuthN/AuthZ, TLS, Multi-tenant (แยกข้อมูลตามลูกค้า/tenant)  

---

## 3. ขอบเขตงานที่ต้องทำ (Must-have)

### 3.1 แหล่งข้อมูล (อย่างน้อย 4 แหล่ง “ยิงได้จริง”)

- **Firewall / Network** – Syslog UDP/TCP 514 หรือ HTTP Ingest  
- **API** – รับ JSON ผ่าน REST/HTTP POST  
- **CrowdStrike** – ใช้ sample JSON/CSV ได้  
- **AWS** – เช่น CloudTrail/ALB/NLB ใช้ไฟล์ตัวอย่างได้  
- **Microsoft 365** – Unified Audit Log ใช้ sample JSON  
- **Microsoft AD/Windows Security** – EventID 4624/4625 ใช้ sample ได้  

**ข้อกำหนดสำคัญ:**  
- อย่างน้อย **4 แหล่ง** ที่ยิงข้อมูลเข้าได้จริง (เช่น Syslog + HTTP API + ไฟล์ JSON batch + สคริปต์จำลอง)  
- ทำ **Schema แบบรวมศูนย์ (Normalize)** ก่อนเก็บ  

### 3.2 ฟีเจอร์ขั้นต่ำ

| ฟีเจอร์ | รายละเอียด |
|--------|-------------|
| **Ingestion** | รับ log หลายรูปแบบ (Syslog / HTTP JSON / File batch) และรองรับอย่างน้อย **2 โปรโตคอล** |
| **Normalization** | แปลง log ทุกชนิดเป็น **Schema กลาง** (ดูหัวข้อ 4 ด้านล่าง) |
| **Storage & Query** | เก็บแบบค้นหาได้ (เช่น OpenSearch / ClickHouse / Postgres+GIN ฯลฯ) |
| **Dashboard** | UI แสดงสรุป: Top IP/User/EventType, Timeline, Filter ตามช่วงเวลา/tenant |
| **Alert** | อย่างน้อย **1 กฎ** (เช่น ล็อกอินล้มเหลวซ้ำจาก IP เดิมภายใน 5 นาที) แสดงในหน้า Alert หรือส่ง Webhook/Email |
| **AuthN/AuthZ** | ผู้ใช้อย่างน้อย **2 บทบาท** (Admin / Viewer) และแยกข้อมูลเป็น **tenant** (parameter หรือ header/claim) |
| **Deployment** | **2 โหมด** – Appliance (เครื่องเดียว/VM, แนะนำ Docker Compose) และ SaaS/Cloud (มี URL ให้กรรมการเข้าได้) |
| **TLS** | เปิด HTTPS อย่างน้อยในโหมด SaaS (Self-signed ได้ถ้าอธิบายขั้นตอนชัดเจน) |
| **Retention** | กำหนดเก็บข้อมูลอย่างน้อย **7 วัน** (ลบ/rollover/partition อย่างใดอย่างหนึ่ง) |

### 3.3 Nice-to-have (ไม่บังคับแต่ได้คะแนนเพิ่ม)

- Multi-tenant จริง (index/table แยก), RBAC ราย field/tenant  
- Enrichment (reverse DNS, geoip) ขณะ ingest  
- CI/CD (เช่น GitHub Actions), IaC (Terraform/Helm)  
- Unit/Integration tests ขั้นต่ำ  

---

## 4. Schema กลาง (แนะนำ – ปรับได้)

ฟิลด์ที่ควรมีเพื่อการค้นหาและแสดงผล:

- `@timestamp` (RFC3339)  
- `tenant`  
- `source` (firewall | crowdstrike | aws | m365 | ad | api | network)  
- `vendor`, `product`  
- `event_type`, `event_subtype`  
- `severity` (0–10)  
- `action` (allow | deny | create | delete | login | logout | alert)  
- `src_ip`, `src_port`, `dst_ip`, `dst_port`, `protocol`  
- `user`, `host`, `process`, `url`, `http_method`, `status_code`  
- `rule_name`, `rule_id`  
- `cloud.account_id`, `cloud.region`, `cloud.service`  
- `raw` (ข้อความดิบ)  
- `_tags` (array)  

---

## 5. สถาปัตยกรรมอ้างอิง (เลือก/ปรับได้)

| ชั้น | ตัวเลือกตัวอย่าง |
|-----|-------------------|
| **Collector/Ingest** | Vector / Fluent Bit / Logstash / Custom (Node/Go/Python) |
| **Storage/Index** | OpenSearch / ClickHouse / PostgreSQL(+JSONB/GIN) / Elasticsearch |
| **Backend API** | FastAPI / Express / Go Fiber / NestJS (มี auth + ingest endpoint) |
| **UI/Dashboard** | React/Vue + Chart library หรือ OpenSearch Dashboards/Grafana |
| **Packaging** | Docker Compose (Appliance) + Cloud VM/Container (SaaS) |

**ข้อกำหนด Appliance ขั้นต่ำ:** Ubuntu 22.04+, 4 vCPU, 8 GB RAM, 40 GB Disk, เปิดพอร์ตที่จำเป็น (เช่น 80/443/514)  

---

## 6. สิ่งที่ต้องส่ง (Deliverables)

### 6.1 Git Repository

| รายการ | คำอธิบาย |
|--------|-----------|
| `/docs/architecture.md` | แผนภาพ + อธิบาย data flow / tenant model |
| `/docs/setup_appliance.md` | ขั้นตอนติดตั้งโหมด Appliance ละเอียด |
| `/docs/setup_saas.md` | ขั้นตอนติดตั้งโหมด SaaS ละเอียด |
| `docker-compose.yml` | และ/หรือ Helm chart + init/seed scripts |
| `.env.example` | ค่าที่ต้องตั้ง, Makefile หรือสคริปต์ run.sh |
| `/samples/` | ไฟล์ log ตัวอย่าง + สคริปต์ส่ง (เช่น send_syslog.sh, post_logs.py) |
| `/backend/`, `/frontend/`, `/ingest/` | โค้ดพร้อม README |
| `/tests/` | อย่างน้อยตัวอย่าง 2–3 เคส |

### 6.2 อื่นๆ

- **Demo Video 30 นาที**: อธิบายสถาปัตยกรรม + เดโม ingest → search → dashboard → alert  
- **URL เดโม (SaaS)** และ/หรือ ไฟล์ OVA/วิธี Spin-up Appliance  
- **Postman/Insomnia Collection** สำหรับ API ingest/search (ถ้ามี)  

---

## 7. Acceptance Checklist (สิ่งที่กรรมการจะทดสอบ)

- [ ] เปิดระบบโหมด Appliance ตามเอกสาร (1 คำสั่งหรือไม่กี่ขั้น)  
- [ ] ส่ง Syslog ตัวอย่าง (เช่น logger/nc) แล้วเห็นใน UI ภายใน 1 นาที  
- [ ] เรียก POST /ingest ด้วย JSON ตัวอย่าง แล้วค้นหาได้  
- [ ] อัปโหลด/ชี้ไฟล์ sample AWS/M365/AD แล้วระบบ normalize ได้  
- [ ] Dashboard แสดง Top N, Timeline, Filter by tenant/source/time ทำงาน  
- [ ] สร้าง Alert rule ตัวอย่างและเห็นการแจ้งเตือน (UI/Email/Webhook)  
- [ ] ทดสอบ RBAC: ผู้ใช้ Viewer เห็นเฉพาะ tenant ของตน  
- [ ] โหมด SaaS เข้าใช้งานผ่าน HTTPS ได้  

---

## 8. เกณฑ์คะแนน (100 คะแนน)

| หมวด | คะแนน |
|------|--------|
| สถาปัตยกรรม & เอกสาร | 15 |
| Ingestion | 20 |
| Normalization/Schema | 10 |
| Storage & Query | 10 |
| Dashboard/UI | 10 |
| Alerting | 10 |
| Security | 10 |
| Deployment | 10 |
| Tests & DX | 5 |
| **รวม** | **100** |

- **คะแนนพิเศษ (สูงสุด +10):** Multi-tenant จริง, Enrichment, CI/CD, IaC, Observability, Hardening  
- **ผ่านขั้นต่ำ:** 60 คะแนน  
- **Strong Hire:** ≥ 85 คะแนน พร้อมอธิบายเหตุผลการออกแบบได้ชัดเจน  

---

## 9. รายการทำทีละขั้น (สรุปสั้น)

1. **ออกแบบสถาปัตยกรรม** → เขียน `/docs/architecture.md`  
2. **Ingest** → รองรับอย่างน้อย 2 โปรโตคอล (เช่น Syslog + HTTP POST) และ 4 แหล่งข้อมูล  
3. **Normalize** → แปลงทุก log เข้า Schema กลางก่อนเก็บ  
4. **Storage & Query** → เลือก DB/Engine ที่ค้นหาได้ + index/partition  
5. **Backend API** → Auth (2 บทบาท), Ingest endpoint, Query API, แยก tenant  
6. **Dashboard** → Top N, Timeline, Filter (เวลา/tenant/source)  
7. **Alert** → อย่างน้อย 1 กฎ + แจ้งเตือน (UI/Webhook/Email)  
8. **Security** → AuthN/AuthZ, RBAC, TLS ในโหมด SaaS  
9. **Deployment** → Docker Compose (Appliance) + วิธี deploy SaaS + Retention 7 วัน  
10. **เอกสาร & สคริปต์** → setup_appliance.md, setup_saas.md, .env.example, Makefile/run.sh, /samples/  
11. **Tests** → อย่างน้อย 2–3 เคสใน `/tests/`  
12. **Demo Video 30 นาที** + URL/OVA ตามที่กำหนดส่ง  

ถ้าต้องการให้ช่วยลงมือทำจริงในโปรเจกต์ (เช่น สร้างโฟลเดอร์, เริ่ม backend/frontend, docker-compose) บอกได้เลยว่าจะเริ่มจากส่วนไหนก่อน (เช่น สถาปัตยกรรม + ingest หรือ backend + schema ก่อน)
