# Restart ทุก service รวม frontend + rebuild เพื่อให้ใช้ config ล่าสุด
# รัน: .\restart-all.ps1

Set-Location $PSScriptRoot

Write-Host "Stopping all containers..." -ForegroundColor Yellow
docker compose down

Write-Host "Building and starting postgres, ingest, backend, frontend..." -ForegroundColor Yellow
docker compose up -d --build

Write-Host "Done. Check: docker compose ps" -ForegroundColor Green
