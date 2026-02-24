#!/bin/bash
# สร้าง self-signed certificate สำหรับ HTTPS (SaaS mode)
# ใช้: ./scripts/gen-cert.sh [IP หรือ hostname]
#
# ตัวอย่าง: ./scripts/gen-cert.sh 203.0.113.50
#           ./scripts/gen-cert.sh demo.example.com

CN=${1:-localhost}
DIR="$(cd "$(dirname "$0")/.." && pwd)"
CERTS="$DIR/certs"
mkdir -p "$CERTS"

echo "Creating self-signed cert for CN=$CN in $CERTS"
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout "$CERTS/key.pem" \
  -out "$CERTS/cert.pem" \
  -subj "/CN=$CN" \
  -addext "subjectAltName=IP:$CN,DNS:$CN,DNS:localhost" 2>/dev/null || \
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout "$CERTS/key.pem" \
  -out "$CERTS/cert.pem" \
  -subj "/CN=$CN"

echo "Done. cert.pem and key.pem in $CERTS"
