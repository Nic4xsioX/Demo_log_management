#!/bin/bash
# รันระบบ Log Management (Appliance mode)
set -e
cd "$(dirname "$0")"
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi
docker-compose up -d
echo "Waiting for services..."
sleep 5
echo "Done. Frontend: http://localhost | Backend: http://localhost:8000 | Ingest: http://localhost:8080"
echo "Run: make seed (or python samples/post_logs.py) to send sample logs"
