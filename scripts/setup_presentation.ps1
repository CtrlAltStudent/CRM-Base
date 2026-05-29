# CRM-Base — przygotowanie laptopa do prezentacji (Windows + PostgreSQL)
# Uruchom w PowerShell z katalogu glownego projektu:
#   Set-ExecutionPolicy -Scope Process Bypass
#   .\scripts\setup_presentation.ps1

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

Write-Host "=== CRM-Base: setup prezentacji ===" -ForegroundColor Cyan

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Brak Pythona w PATH. Zainstaluj Python 3.13+."
}

if (-not (Test-Path ".venv")) {
    Write-Host "Tworzenie venv..."
    python -m venv .venv
}

& .\.venv\Scripts\Activate.ps1
python -m pip install -q --upgrade pip
python -m pip install -q -r requirements.txt

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Utworzono .env z .env.example — ustaw POSTGRES_PASSWORD!" -ForegroundColor Yellow
}

# Wczytaj .env (proste parsowanie)
Get-Content ".env" | ForEach-Object {
    if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
        $name = $matches[1].Trim()
        $value = $matches[2].Trim().Trim('"')
        Set-Item -Path "env:$name" -Value $value
    }
}

Remove-Item Env:DJANGO_USE_SQLITE -ErrorAction SilentlyContinue

Write-Host "Migracje..."
python manage.py migrate

Write-Host "Dane demo..."
python manage.py seed_demo_data --reset

Write-Host "Weryfikacja..."
python manage.py verify_presentation

Write-Host ""
Write-Host "=== Gotowe ===" -ForegroundColor Green
Write-Host "1. Zaloguj sie: http://127.0.0.1:8000/login/"
Write-Host "   Uzytkownik: manager_north  Haslo: DemoPass123!"
Write-Host "2. Uruchom serwer: python manage.py runserver"
Write-Host "3. pgAdmin: docs/PGADMIN_PREZENTACJA.md + docs/demo_queries.sql"
Write-Host ""
