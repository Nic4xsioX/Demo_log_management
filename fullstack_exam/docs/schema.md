# Central Log Schema

Schema กลางสำหรับ normalize log ทุกชนิดก่อนเก็บในฐานข้อมูล

---

## ฟิลด์หลัก

| ฟิลด์ | ชนิด | คำอธิบาย |
|-------|------|----------|
| `@timestamp` | RFC3339 string | เวลาเกิดเหตุการณ์ |
| `tenant` | string | ลูกค้า/องค์กร (ใช้แยกข้อมูล) |
| `source` | enum | firewall \| crowdstrike \| aws \| m365 \| ad \| api \| network |
| `vendor` | string | ผู้ผลิต/ระบบต้นทาง |
| `product` | string | ผลิตภัณฑ์/ระบบย่อย |
| `event_type` | string | ประเภทเหตุการณ์ (เช่น LogonFailed, malware_detected) |
| `event_subtype` | string | ประเภทย่อย (ถ้ามี) |
| `severity` | 0–10 | ระดับความรุนแรง |
| `action` | enum | allow \| deny \| create \| delete \| login \| logout \| alert |
| `src_ip` | string | IP ต้นทาง |
| `src_port` | number | พอร์ตต้นทาง |
| `dst_ip` | string | IP ปลายทาง |
| `dst_port` | number | พอร์ตปลายทาง |
| `protocol` | string | เช่น tcp, udp, http |
| `user` | string | ผู้ใช้ที่เกี่ยวข้อง |
| `host` | string | โฮสต์/เครื่อง |
| `process` | string | โปรเซสที่เกี่ยวข้อง |
| `url` | string | URL (ถ้าเป็น HTTP) |
| `http_method` | string | GET, POST, etc. |
| `status_code` | number | HTTP status |
| `rule_name` | string | ชื่อกฎที่ triggered |
| `rule_id` | string | ID ของกฎ |
| `cloud.account_id` | string | Cloud account (AWS, etc.) |
| `cloud.region` | string | Cloud region |
| `cloud.service` | string | Cloud service (iam, s3, etc.) |
| `raw` | string | ข้อความดิบ (เก็บต้นฉบับ) |
| `_tags` | string[] | แท็กเสริม |

---

## JSON Schema (สำหรับ validation)

```json
{
  "type": "object",
  "properties": {
    "@timestamp": { "type": "string", "format": "date-time" },
    "tenant": { "type": "string" },
    "source": {
      "type": "string",
      "enum": ["firewall", "crowdstrike", "aws", "m365", "ad", "api", "network"]
    },
    "vendor": { "type": "string" },
    "product": { "type": "string" },
    "event_type": { "type": "string" },
    "event_subtype": { "type": "string" },
    "severity": { "type": "integer", "minimum": 0, "maximum": 10 },
    "action": {
      "type": "string",
      "enum": ["allow", "deny", "create", "delete", "login", "logout", "alert"]
    },
    "src_ip": { "type": "string" },
    "src_port": { "type": "integer" },
    "dst_ip": { "type": "string" },
    "dst_port": { "type": "integer" },
    "protocol": { "type": "string" },
    "user": { "type": "string" },
    "host": { "type": "string" },
    "process": { "type": "string" },
    "url": { "type": "string" },
    "http_method": { "type": "string" },
    "status_code": { "type": "integer" },
    "rule_name": { "type": "string" },
    "rule_id": { "type": "string" },
    "cloud": {
      "type": "object",
      "properties": {
        "account_id": { "type": "string" },
        "region": { "type": "string" },
        "service": { "type": "string" }
      }
    },
    "raw": { "type": "string" },
    "_tags": { "type": "array", "items": { "type": "string" } }
  },
  "required": ["@timestamp", "tenant", "source"],
  "additionalProperties": true
}
```

---

## การเก็บใน PostgreSQL

```sql
CREATE TABLE logs (
  id          BIGSERIAL PRIMARY KEY,
  tenant      VARCHAR(64) NOT NULL,
  timestamp   TIMESTAMPTZ NOT NULL,
  data        JSONB NOT NULL,
  raw         TEXT,
  created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_logs_tenant ON logs(tenant);
CREATE INDEX idx_logs_timestamp ON logs(timestamp);
CREATE INDEX idx_logs_data_gin ON logs USING GIN (data jsonb_path_ops);
```

- `data` = โครงสร้าง Schema กลางแบบ JSONB  
- `raw` = ข้อความดิบ  
- Query ค้นหาจะใช้ GIN index บน `data`
