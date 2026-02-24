#!/usr/bin/env python3
"""
ยิง log ผ่าน HTTP POST /ingest
ใช้: python post_logs.py [--url URL] [--count N]
"""
import argparse
import json
import os
import sys

try:
    import requests
except ImportError:
    print(" pip install requests")
    sys.exit(1)

SAMPLES_DIR = os.path.dirname(os.path.abspath(__file__))


def load_json(name: str) -> dict | list:
    path = os.path.join(SAMPLES_DIR, name)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def post_one(url: str, obj: dict) -> bool:
    try:
        r = requests.post(url, json=obj, timeout=5)
        r.raise_for_status()
        return True
    except Exception as e:
        print(f" Error: {e}")
        return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", default=os.getenv("INGEST_URL", "http://localhost:8080/ingest"))
    p.add_argument("--count", type=int, default=1, help="Repeat count")
    args = p.parse_args()

    samples = [
        ("sample_api.json", load_json("sample_api.json")),
        ("sample_crowdstrike.json", load_json("sample_crowdstrike.json")),
        ("sample_aws.json", load_json("sample_aws.json")),
        ("sample_m365.json", load_json("sample_m365.json")),
        ("sample_ad.json", load_json("sample_ad.json")),
    ]

    ok = 0
    for name, obj in samples:
        for _ in range(args.count):
            if post_one(args.url, obj):
                ok += 1
                print(f" OK {name}")
            else:
                print(f" FAIL {name}")

    print(f"\nIngested {ok} logs to {args.url}")


if __name__ == "__main__":
    main()
