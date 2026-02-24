import os
from urllib.parse import urlparse, urlunparse

url = os.getenv(
    "DATABASE_URL",
    "postgresql://logadmin:logadmin123@localhost:5432/logdb",
)
# บังคับใช้ database ชื่อ logdb (Postgres สร้างแค่ logdb ไม่มี logadmin)
parsed = urlparse(url)
db_name = parsed.path.strip("/").split("/")[0].split("?")[0]
if db_name == "logadmin":
    new_path = "/logdb" + ("?" + parsed.query if parsed.query else "")
    url = urlunparse(parsed._replace(path=new_path))
DATABASE_URL = url
SYSLOG_PORT = int(os.getenv("SYSLOG_PORT", "514"))
HTTP_PORT = int(os.getenv("HTTP_INGEST_PORT", "8080"))
DEFAULT_TENANT = os.getenv("DEFAULT_TENANT", "demo")
