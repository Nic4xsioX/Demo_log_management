# รันระบบ Log Management (Appliance mode)
Set-Location $PSScriptRoot
if (-not (Test-Path .env)) {
  Copy-Item .env.example .env
  Write-Host "Created .env from .env.example"
}
docker-compose up -d
Write-Host "Waiting for services..."
Start-Sleep -Seconds 5
Write-Host "Done. Frontend: http://localhost | Backend: http://localhost:8000 | Ingest: http://localhost:8080"
Write-Host "Run: python samples/post_logs.py to send sample logs"
