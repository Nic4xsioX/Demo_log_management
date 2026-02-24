# สร้าง self-signed certificate สำหรับ HTTPS (SaaS mode) - Windows
# ใช้: .\scripts\gen-cert.ps1
#      .\scripts\gen-cert.ps1 -CN "127.0.0.1"
# ไม่ต้องรัน as Administrator ถ้ามี OpenSSL (เช่น ติดตั้ง Git for Windows)

param([string]$CN = "127.0.0.1")

$dir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$certs = Join-Path $dir "certs"
New-Item -ItemType Directory -Force -Path $certs | Out-Null

$certPath = Join-Path $certs "cert.pem"
$keyPath = Join-Path $certs "key.pem"

Write-Host "Creating self-signed cert for CN=$CN in $certs"

# ลองใช้ OpenSSL ก่อน (มักมีใน Git for Windows หรือติดตั้งแยก)
$openssl = $null
if (Get-Command openssl -ErrorAction SilentlyContinue) {
    $openssl = "openssl"
} elseif (Test-Path "C:\Program Files\Git\usr\bin\openssl.exe") {
    $openssl = "C:\Program Files\Git\usr\bin\openssl.exe"
} elseif (Test-Path "C:\Program Files (x86)\Git\usr\bin\openssl.exe") {
    $openssl = "C:\Program Files (x86)\Git\usr\bin\openssl.exe"
}

if ($openssl) {
    try {
        # OpenSSL 3.x รองรับ -addext; เวอร์ชันเก่าอาจไม่มี
        & $openssl req -x509 -nodes -days 365 -newkey rsa:2048 `
            -keyout $keyPath -out $certPath `
            -subj "/CN=$CN" `
            -addext "subjectAltName=IP:$CN,DNS:$CN,DNS:localhost" 2>$null
        if ($LASTEXITCODE -ne 0) {
            & $openssl req -x509 -nodes -days 365 -newkey rsa:2048 `
                -keyout $keyPath -out $certPath -subj "/CN=$CN"
        }
        if (Test-Path $certPath -PathType Leaf) {
            Write-Host "Done. cert.pem and key.pem in $certs" -ForegroundColor Green
            exit 0
        }
    } catch {
        Write-Host "OpenSSL failed: $_" -ForegroundColor Yellow
    }
}

# ไม่มี OpenSSL หรือใช้ไม่ได้ -> แนะนำวิธีอื่น
Write-Host ""
Write-Host "OpenSSL not found. To create certs without Administrator:" -ForegroundColor Yellow
Write-Host "  1. Install Git for Windows (includes OpenSSL), then run this script again."
Write-Host "  2. Or run in Git Bash: bash scripts/gen-cert.sh $CN"
Write-Host "  3. Or install OpenSSL and run:"
Write-Host "     openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout certs/key.pem -out certs/cert.pem -subj /CN=$CN"
Write-Host ""
Write-Host "To use Windows certificate (requires Run as Administrator):" -ForegroundColor Yellow
Write-Host "  Right-click PowerShell -> Run as administrator, then run: .\scripts\gen-cert.ps1 -CN 127.0.0.1"
exit 1
