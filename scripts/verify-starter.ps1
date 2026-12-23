# Quick verification that the Intermediate Starter is intact
# Run from project root: .\scripts\verify-starter.ps1

$ErrorActionPreference = "Continue"
$root = Get-Location
$failed = 0

function Check-Path($rel) {
    $p = Join-Path $root $rel
    if (Test-Path $p) {
        Write-Host "  [OK] $rel" -ForegroundColor Green
    } else {
        Write-Host "  [MISSING] $rel" -ForegroundColor Red
        $script:failed++
    }
}

Write-Host "=== DengueSense Starter Verification ===" -ForegroundColor Cyan

Write-Host "`nCore files:"
Check-Path "docker-compose.yml"
Check-Path ".env.example"
Check-Path ".gitignore"
Check-Path "README.md"
Check-Path "database/init.sql"
Check-Path "data/sample_dengue_events.csv"

Write-Host "`nProducer:"
Check-Path "producer/requirements.txt"
Check-Path "producer/src/main.py"
Check-Path "producer/src/validator.py"
Check-Path "producer/src/kafka_producer.py"
Check-Path "producer/src/models.py"
Check-Path "producer/tests/test_validator.py"

Write-Host "`nBackend:"
Check-Path "backend/pom.xml"
Check-Path "backend/src/main/java/com/denguesense/DengueSenseApplication.java"
Check-Path "backend/src/main/java/com/denguesense/controller/SurveillanceController.java"
Check-Path "backend/src/main/resources/application.yml"

Write-Host "`nFrontend:"
Check-Path "frontend/package.json"
Check-Path "frontend/src/App.tsx"
Check-Path "frontend/src/services/api.ts"

Write-Host "`nStreaming / Monitoring / Docs:"
Check-Path "streaming/src/stream_job.py"
Check-Path "monitoring/prometheus.yml"
Check-Path "docs/ARCHITECTURE.md"
Check-Path "docs/ROADMAP.md"
Check-Path ".github/workflows/ci.yml"

Write-Host ""
if ($failed -eq 0) {
    Write-Host "All required starter files are present." -ForegroundColor Green
    exit 0
} else {
    Write-Host "$failed file(s) missing." -ForegroundColor Red
    exit 1
}
