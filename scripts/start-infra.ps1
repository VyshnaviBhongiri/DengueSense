# Start DengueSense infrastructure (Kafka, PostgreSQL, monitoring)
# Run from project root: .\scripts\start-infra.ps1

$ErrorActionPreference = "Stop"

Write-Host "=== DengueSense Infrastructure ===" -ForegroundColor Cyan

if (-not (Test-Path "docker-compose.yml")) {
    Write-Host "ERROR: Run this script from the DengueSense project root." -ForegroundColor Red
    exit 1
}

Write-Host "Starting containers..." -ForegroundColor Yellow
docker compose up -d

Write-Host "`nWaiting for services to become healthy (up to 90s)..." -ForegroundColor Yellow
$deadline = (Get-Date).AddSeconds(90)
do {
    Start-Sleep -Seconds 5
    $ps = docker compose ps --format json 2>$null | ConvertFrom-Json
    $kafkaOk = $false
    $pgOk = $false
    foreach ($svc in $ps) {
        if ($svc.Service -eq "kafka" -and $svc.Health -eq "healthy") { $kafkaOk = $true }
        if ($svc.Service -eq "postgres" -and $svc.Health -eq "healthy") { $pgOk = $true }
    }
    if ($kafkaOk -and $pgOk) { break }
    Write-Host "  still waiting..." -ForegroundColor DarkGray
} while ((Get-Date) -lt $deadline)

Write-Host "`nService status:" -ForegroundColor Cyan
docker compose ps

Write-Host "`nKafka topics:" -ForegroundColor Cyan
docker exec denguesense-kafka kafka-topics --bootstrap-server localhost:9092 --list

Write-Host "`nDone. Next steps:" -ForegroundColor Green
Write-Host "  1. Activate producer venv and publish events"
Write-Host "  2. Start Spring Boot backend: cd backend; mvn spring-boot:run"
Write-Host "  3. Start frontend: cd frontend; npm install; npm run dev"
