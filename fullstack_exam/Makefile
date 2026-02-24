# Log Management Demo - Makefile

.PHONY: up down logs build seed test help

help:
	@echo "Log Management Demo - คำสั่งใช้งาน"
	@echo "  make up    - รัน Docker Compose (Appliance mode)"
	@echo "  make down  - หยุดและลบ containers"
	@echo "  make build - build images ใหม่"
	@echo "  make logs  - ดู logs"
	@echo "  make seed  - ยิง sample logs (ต้องรัน up ก่อน)"
	@echo "  make test  - รัน tests (ต้องรัน up ก่อน)"

up:
	docker-compose up -d

down:
	docker-compose down

build:
	docker-compose build

logs:
	docker-compose logs -f

seed:
	@echo "ส่ง sample logs..."
	@python samples/send_syslog.py 2>/dev/null || bash samples/send_syslog.sh 2>/dev/null || echo "รัน: python samples/send_syslog.py"
	@python samples/post_logs.py --url http://localhost:8080/ingest 2>/dev/null || echo "รัน: pip install -r samples/requirements.txt && python samples/post_logs.py --url http://localhost:8080/ingest"

test:
	@pip install -q -r tests/requirements.txt 2>/dev/null || true
	@echo "Running tests..."
	@python -m pytest tests/ -v
