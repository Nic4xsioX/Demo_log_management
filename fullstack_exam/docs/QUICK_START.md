# Quick Start – Spin-up ใน 1 คำสั่ง

สำหรับกรรมการทดสอบระบบอย่างรวดเร็ว

---

## Appliance (เครื่องเดียว)

```bash
git clone <REPO_URL> logmgmt && cd logmgmt
cp .env.example .env
docker compose up -d
```

รอ ~1 นาที แล้วเข้า **http://localhost**

**Login:** admin / admin123

---

## ยิง sample logs

```bash
python samples/post_logs.py --url http://localhost:8080/ingest
python samples/send_syslog.py
```

---

## SaaS (HTTPS)

```bash
./scripts/gen-cert.sh YOUR_VM_IP
docker compose -f docker-compose.yml -f docker-compose.saas.yml up -d
```

เข้า **https://YOUR_VM_IP** (self-signed – คลิก Advanced → Proceed)
