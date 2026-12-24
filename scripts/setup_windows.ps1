# STUDYVERSE AI — Phase 1 Windows Setup Helper (PowerShell)
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Write-Host "STUDYVERSE AI — Phase 1 Setup" -ForegroundColor Cyan

if (-not (Test-Path ".\backend\.env")) {
    Copy-Item ".\env\.env.backend.example" ".\backend\.env"
    Write-Host "Created backend\.env from template."
}
if (-not (Test-Path ".\web\.env")) {
    Copy-Item ".\env\.env.web.example" ".\web\.env"
    Write-Host "Created web\.env from template."
}
if (-not (Test-Path ".\docker\.env")) {
    Copy-Item ".\env\.env.docker.example" ".\docker\.env"
    Write-Host "Created docker\.env from template."
}

Write-Host "Running Phase 1 foundation verification..." -ForegroundColor Yellow
python ".\scripts\verify_phase1.py"
