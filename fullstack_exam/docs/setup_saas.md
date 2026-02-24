# Setup SaaS / Cloud Mode

โหมด SaaS = รันบน Cloud VM มี URL ให้กรรมการเข้าใช้งานได้ โดยใช้ HTTPS

---

## สถานที่ Deploy (ตัวอย่าง)

- AWS EC2
- GCP Compute Engine
- Azure VM
- DigitalOcean Droplet
- VPS อื่นๆ

**ข้อกำหนด:** Ubuntu 22.04+, 4 vCPU, 8 GB RAM, 40 GB Disk

---

## ขั้นตอน Deploy บน Cloud (HTTPS + Self-signed)

### 1. สร้าง VM และติดตั้ง Docker

```bash
# SSH เข้า VM
ssh user@YOUR_VM_IP

# ติดตั้ง Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Logout / Login ใหม่
```

### 2. Clone โปรเจกต์

```bash
cd /opt
git clone <REPO_URL> logmgmt
cd logmgmt
```

### 3. สร้าง Self-signed Certificate สำหรับ HTTPS

```bash
# ใช้สคริปต์ (แทน YOUR_VM_IP ด้วย Public IP ของ VM)
./scripts/gen-cert.sh YOUR_VM_IP
```

หรือสร้างด้วยมือ:
```bash
mkdir -p certs
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout certs/key.pem -out certs/cert.pem \
  -subj "/CN=YOUR_VM_IP" \
  -addext "subjectAltName=IP:YOUR_VM_IP,DNS:localhost"
```

แทน `YOUR_VM_IP` ด้วย Public IP ของ VM

### 4. รันโหมด SaaS (พร้อม HTTPS)

```bash
cp .env.example .env

# แก้ JWT_SECRET และ POSTGRES_PASSWORD ให้แข็งแรง
nano .env

# รัน compose สำหรับ SaaS (มี nginx HTTPS reverse proxy)
docker compose -f docker-compose.yml -f docker-compose.saas.yml up -d
```

### 5. เปิดพอร์ตใน Firewall

| พอร์ต | โปรโตคอล | คำอธิบาย |
|-------|----------|----------|
| 443 | TCP | HTTPS |
| 514 | UDP | Syslog (ถ้าต้องการรับจากภายนอก) |
| 8080 | TCP | HTTP Ingest (ถ้าต้องการให้ยิงจากภายนอก) |

**ตัวอย่าง (UFW):**
```bash
sudo ufw allow 443/tcp
sudo ufw allow 514/udp
sudo ufw allow 8080/tcp
sudo ufw enable
```

---

## การเข้าใช้งาน (SaaS)

| URL | บริการ |
|-----|--------|
| **https://YOUR_VM_IP** | Frontend (Dashboard) |
| https://YOUR_VM_IP/api/... | Backend API |
| http://YOUR_VM_IP:8080/ingest | Ingest HTTP (POST) |

**หมายเหตุ:** Self-signed cert จะถูกเบราว์เซอร์แจ้งเตือน "ไม่ปลอดภัย" ให้คลิก **Advanced** → **Proceed** เพื่อเข้าใช้งาน

---

## (ทางเลือก) Let's Encrypt สำหรับ Domain

ถ้ามีโดเมนชี้มาที่ VM:

1. ติดตั้ง Certbot
2. สร้าง cert: `certbot certonly --standalone -d yourdomain.com`
3. แก้ไข `docker-compose.saas.yml` ให้ชี้ไปที่ `/etc/letsencrypt/...`
4. หรือใช้ Traefik/Caddy ที่รองรับ auto SSL

---

## ทดสอบตาม Acceptance

- [ ] เข้า https://YOUR_VM_IP ได้ (HTTPS ทำงาน)
- [ ] Login ได้
- [ ] ส่ง POST /ingest ไปที่ http://YOUR_VM_IP:8080/ingest แล้วเห็นใน Dashboard
- [ ] RBAC: Viewer เห็นเฉพาะ tenant ของตน
