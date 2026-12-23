# Stop DengueSense infrastructure
# Run from project root: .\scripts\stop-infra.ps1

Write-Host "Stopping DengueSense containers..." -ForegroundColor Yellow
docker compose down
Write-Host "Stopped. Volumes retained (data persists). Use 'docker compose down -v' to wipe data." -ForegroundColor Green
