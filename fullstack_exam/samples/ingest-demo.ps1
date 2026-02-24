# ส่ง log ไปยัง HTTP Ingest (ใช้บน Windows แทน curl ที่ escape JSON ยาก)
# ใช้เวลา "ตอนนี้" และ "1 นาทีที่แล้ว" เพื่อให้กฎ Alert (5 นาที) ตรวจจับได้
# รัน: .\samples\ingest-demo.ps1

$baseUrl = "http://localhost:8080"
$now = [DateTime]::UtcNow
$t1 = $now.AddMinutes(-1).ToString("yyyy-MM-ddTHH:mm:ssZ")
$t2 = $now.ToString("yyyy-MM-ddTHH:mm:ssZ")

$body1 = @{
    tenant     = "demoA"
    source     = "api"
    event_type = "app_login_failed"
    user       = "u1"
    ip         = "203.0.113.99"
    "@timestamp" = $t1
} | ConvertTo-Json

$body2 = @{
    tenant     = "demoA"
    source     = "api"
    event_type = "app_login_failed"
    user       = "u2"
    ip         = "203.0.113.99"
    "@timestamp" = $t2
} | ConvertTo-Json

try {
    $r1 = Invoke-RestMethod -Uri "$baseUrl/ingest" -Method Post -Body $body1 -ContentType "application/json"
    Write-Host "Request 1: $r1"
    $r2 = Invoke-RestMethod -Uri "$baseUrl/ingest" -Method Post -Body $body2 -ContentType "application/json"
    Write-Host "Request 2: $r2"
} catch {
    Write-Host "Error: $_" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = [System.IO.StreamReader]::new($_.Exception.Response.GetResponseStream())
        Write-Host $reader.ReadToEnd()
    }
}
