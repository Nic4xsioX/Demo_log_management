#!/bin/bash
# ส่ง Syslog ไปยัง Ingest (UDP 514)
# ใช้: ./send_syslog.sh [host] [port]

HOST=${1:-localhost}
PORT=${2:-514}

echo "Sending syslog to $HOST:$PORT"

# Firewall sample
echo '<134>Aug 20 12:44:56 fw01 vendor=demo product=ngfw action=deny src=10.0.1.10 dst=8.8.8.8 spt=5353 dpt=53 proto=udp msg=DNS blocked policy=Block-DNS tenant=demoA' | nc -u -w1 $HOST $PORT

# Network sample
echo '<190>Aug 20 13:01:02 r1 if=ge-0/0/1 event=link-down mac=aa:bb:cc:dd:ee:ff reason=carrier-loss tenant=demoA' | nc -u -w1 $HOST $PORT

echo "Done. Check UI or: curl -s http://localhost:8000/api/logs (when backend is ready)"
