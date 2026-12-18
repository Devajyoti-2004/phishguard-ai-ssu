# Start PhishGuard AI on LAN so Android phones on the same Wi-Fi can connect & install the PWA
$ErrorActionPreference = "Stop"
$backend = Join-Path $PSScriptRoot "backend"
$uvicorn = Join-Path $PSScriptRoot ".venv\Scripts\uvicorn.exe"

$ips = Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "169.254.*" -and $_.PrefixOrigin -ne "WellKnown" } |
    Select-Object -ExpandProperty IPAddress

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " PhishGuard AI Server (Desktop + Android PWA Mode)" -ForegroundColor Cyan
Write-Host " Local PC URL : http://127.0.0.1:8000" -ForegroundColor Green
foreach ($ip in $ips) {
    Write-Host " Android URL  : http://${ip}:8000" -ForegroundColor Yellow
}
Write-Host " On Android Chrome: open the Android URL -> Menu -> Install app" -ForegroundColor Gray
Write-Host "==========================================================" -ForegroundColor Cyan

Set-Location $backend
& $uvicorn app:app --host 0.0.0.0 --port 8000
