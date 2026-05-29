#!/usr/bin/env bash
# CRM-Base — przygotowanie laptopa do prezentacji (Linux/macOS + PostgreSQL)
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== CRM-Base: setup prezentacji ==="

command -v python3 >/dev/null || { echo "Brak python3"; exit 1; }

if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Utworzono .env — ustaw POSTGRES_PASSWORD!"
fi

set -a
# shellcheck disable=SC1091
source .env
set +a
unset DJANGO_USE_SQLITE

python manage.py migrate
python manage.py seed_demo_data --reset
python manage.py verify_presentation

echo ""
echo "=== Gotowe ==="
echo "1. Logowanie: http://127.0.0.1:8000/login/  (manager_north / DemoPass123!)"
echo "2. Serwer: python manage.py runserver"
echo "3. pgAdmin: docs/PGADMIN_PREZENTACJA.md"
