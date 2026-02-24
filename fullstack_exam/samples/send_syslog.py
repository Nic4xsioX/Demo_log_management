#!/usr/bin/env python3
"""
ยิง Syslog ไปยัง Ingest (UDP 514) - ใช้ได้บน Windows
ใช้: python send_syslog.py [--host HOST] [--port PORT]
"""
import argparse
import socket
import sys

MESSAGES = [
    '<134>Aug 20 12:44:56 fw01 vendor=demo product=ngfw action=deny src=10.0.1.10 dst=8.8.8.8 spt=5353 dpt=53 proto=udp msg=DNS blocked policy=Block-DNS tenant=demoA',
    '<190>Aug 20 13:01:02 r1 if=ge-0/0/1 event=link-down mac=aa:bb:cc:dd:ee:ff reason=carrier-loss tenant=demoA',
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=514)
    args = p.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        for msg in MESSAGES:
            sock.sendto(msg.encode("utf-8"), (args.host, args.port))
            print(f" Sent: {msg[:60]}...")
    except Exception as e:
        print(f" Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        sock.close()
    print(f"\nDone. Sent {len(MESSAGES)} messages to {args.host}:{args.port}")


if __name__ == "__main__":
    main()
