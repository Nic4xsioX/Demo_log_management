# Tests

## การรัน

```bash
cd tests
pip install -r requirements.txt
```

**ต้องรันระบบก่อน** (postgres, ingest, backend):
```bash
docker compose up -d postgres ingest backend
```

### รันทุก tests
```bash
python -m pytest tests/ -v

# หรือจาก root
cd fullstack_exam
python -m pytest -v
```

### รันเฉพาะ Backend API
```bash
API_URL=http://localhost:8000 python -m pytest tests/test_backend_api.py -v
```

### รันเฉพาะ Ingest API
```bash
INGEST_URL=http://localhost:8080 python -m pytest tests/test_ingest_api.py -v
```

### Standalone (ไม่มี pytest)
```bash
python tests/test_backend_api.py
python tests/test_ingest_api.py
```

## Test cases

| ไฟล์ | เคส |
|------|-----|
| test_backend_api.py | login, search logs (auth), viewer tenant, search with token |
| test_ingest_api.py | ingest health, POST single, POST batch, invalid JSON 400 |
