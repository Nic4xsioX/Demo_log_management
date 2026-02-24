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
JWT_SECRET = os.getenv("JWT_SECRET", "change-me-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60 * 24  # 24 hours
