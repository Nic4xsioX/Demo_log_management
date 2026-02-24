# Ingest Service - Syslog + HTTP

FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir asyncpg aiohttp
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 514/udp 8080
CMD ["python", "main.py"]
