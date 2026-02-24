"""Normalize logs from various sources to central schema."""
import json
import re
from datetime import datetime
from typing import Any


def _parse_syslog_timestamp(s: str, year: int = None) -> datetime | None:
    """Parse syslog timestamp: Aug 20 12:44:56 or 2025-08-20T07:20:00Z."""
    year = year or datetime.utcnow().year
    months = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
              "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
    m = re.match(r"(\w{3})\s+(\d{1,2})\s+(\d{1,2}):(\d{2}):(\d{2})", s.strip())
    if m:
        mon, day, h, mi, sec = m.groups()
        return datetime(year, months.get(mon, 1), int(day), int(h), int(mi), int(sec))
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return datetime.utcnow()


def _to_rfc3339(dt: datetime) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=None)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_syslog(raw: str) -> dict:
    """
    Parse syslog message like:
    <134>Aug 20 12:44:56 fw01 vendor=demo product=ngfw action=deny src=10.0.1.10 dst=8.8.8.8 ...
    """
    tenant = "demo"
    source = "firewall"
    ts = datetime.utcnow()

    # Parse PRI
    pri_match = re.match(r"<(\d+)>", raw)
    severity = 5
    if pri_match:
        pri = int(pri_match.group(1))
        severity = min(pri % 8, 7)  # 0-7
        raw = raw[pri_match.end():].strip()

    # Parse timestamp + hostname (Aug 20 12:44:56 hostname msg)
    parts = raw.split(None, 4)
    if len(parts) >= 4:
        ts = _parse_syslog_timestamp(f"{parts[0]} {parts[1]} {parts[2]}") or ts
        hostname = parts[3]
    else:
        hostname = "unknown"

    # Key=value pairs
    kv = {}
    for m in re.finditer(r"(\w+)=([^\s]+)", raw):
        k, v = m.group(1), m.group(2)
        kv[k.lower()] = v

    # Determine source from content
    if "event=link-down" in raw or "if=" in raw:
        source = "network"
    if "vendor" in kv:
        tenant = kv.get("tenant", kv.get("vendor", "demo"))

    data = {
        "@timestamp": _to_rfc3339(ts),
        "tenant": kv.get("tenant", tenant),
        "source": source,
        "vendor": kv.get("vendor", ""),
        "product": kv.get("product", ""),
        "event_type": kv.get("event_type", kv.get("event", "unknown")),
        "severity": int(kv["severity"]) if "severity" in kv and kv["severity"].isdigit() else severity,
        "action": kv.get("action", "alert") if kv.get("action") in ("allow", "deny") else "alert",
        "src_ip": kv.get("src", kv.get("ip", "")),
        "dst_ip": kv.get("dst", ""),
        "src_port": int(kv["spt"]) if "spt" in kv and kv["spt"].isdigit() else None,
        "dst_port": int(kv["dpt"]) if "dpt" in kv and kv["dpt"].isdigit() else None,
        "protocol": kv.get("proto", ""),
        "host": kv.get("host", hostname),
        "rule_name": kv.get("policy", kv.get("rule_name", "")),
        "raw": raw,
        "_tags": ["syslog"],
    }
    return {k: v for k, v in data.items() if v is not None and v != ""}


def normalize_api_json(obj: dict) -> dict:
    """Normalize JSON from POST /ingest (api, crowdstrike, aws, m365, ad)."""
    tenant = obj.get("tenant", "demo")
    source = obj.get("source", "api")

    ts = obj.get("@timestamp")
    if isinstance(ts, str):
        try:
            dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except Exception:
            dt = datetime.utcnow()
    else:
        dt = datetime.utcnow()
    ts_str = _to_rfc3339(dt) if hasattr(dt, "strftime") else str(ts)

    out = {
        "@timestamp": ts_str,
        "tenant": tenant,
        "source": source,
        "vendor": obj.get("vendor", ""),
        "product": obj.get("product", ""),
        "event_type": obj.get("event_type", "unknown"),
        "event_subtype": obj.get("event_subtype", ""),
        "severity": _safe_int(obj.get("severity"), 5),
        "action": obj.get("action", "alert"),
        "src_ip": obj.get("ip", obj.get("src_ip", "")),
        "user": obj.get("user", ""),
        "host": obj.get("host", ""),
        "process": obj.get("process", ""),
        "status_code": _safe_int(obj.get("status_code")),
        "rule_name": obj.get("rule_name", ""),
        "rule_id": obj.get("rule_id", ""),
        "raw": json_dump(obj),
        "_tags": [source],
    }

    if "cloud" in obj and isinstance(obj["cloud"], dict):
        out["cloud"] = {
            "account_id": obj["cloud"].get("account_id", ""),
            "region": obj["cloud"].get("region", ""),
            "service": obj["cloud"].get("service", ""),
        }

    return {k: v for k, v in out.items() if v is not None and v != "" and v != {}}


def _safe_int(v, default=None):
    if v is None:
        return default
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def json_dump(obj: Any) -> str:
    try:
        return json.dumps(obj, default=str)
    except Exception:
        return str(obj)
