# Szybki start — prezentacja na nowym laptopie

Cel: po `git clone` uruchomic CRM z **pelna warstwa PostgreSQL** (widoki, procedury, triggery) i pokazac projekt na obronie.

## 1. Oprogramowanie

| Narzedzie | Wersja |
|-----------|--------|
| Python | 3.13+ |
| PostgreSQL | 14+ |
| pgAdmin 4 | opcjonalnie, zalecane do pokazu DB |

### Windows

1. Zainstaluj [Python](https://www.python.org/downloads/) i [PostgreSQL](https://www.postgresql.org/download/windows/).
2. W pgAdmin lub `psql` utworz baze `crm_base` (uzytkownik `postgres` + haslo z instalacji).

### Ubuntu

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip libpq-dev postgresql postgresql-contrib
sudo -u postgres psql -c "CREATE DATABASE crm_base;"
```

## 2. Klon i konfiguracja

```bash
git clone https://github.com/CtrlAltStudent/CRM-Base.git
cd CRM-Base
cp .env.example .env    # Windows: copy .env.example .env
```

Edytuj `.env` — ustaw **POSTGRES_PASSWORD** zgodnie z instalacja PostgreSQL.

## 3. Automatyczny setup

**Windows (PowerShell):**

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup_presentation.ps1
```

**Linux / macOS:**

```bash
chmod +x scripts/setup_presentation.sh
./scripts/setup_presentation.sh
```

Skrypt: venv → pip → migrate → dane demo → `verify_presentation`.

## 4. Uruchomienie

```bash
# Windows: .\.venv\Scripts\Activate.ps1
# Linux:   source .venv/bin/activate
python manage.py runserver
```

- Panel: http://127.0.0.1:8000/
- Logowanie: http://127.0.0.1:8000/login/

## 5. Konta demo

Haslo dla wszystkich: **`DemoPass123!`**

| Login | Rola | Do czego na demo |
|-------|------|------------------|
| `manager_north` | Sales Manager | Edycja danych, pelny flow |
| `rep_north_1` | Sales Rep | Podglad (ograniczone edycje) |
| `admin_chem` | Admin | Django admin `/admin/` |
| `finance_1` | Finance | Platnosci |

## 6. Prezentacja — co gdzie pokazac

| Temat | Narzedzie |
|-------|-----------|
| UI, KPI, lejek | Przeglądarka → Dashboard |
| Tabele, widoki, triggery | pgAdmin → [PGADMIN_PREZENTACJA.md](PGADMIN_PREZENTACJA.md) |
| Zapytania SQL | [demo_queries.sql](demo_queries.sql) |
| Scenariusz mowiony | [PRESENTATION_SCENARIO.md](PRESENTATION_SCENARIO.md) |
| Diagram relacji | pgAdmin Generate ERD lub [ERD.md](ERD.md) |

## 7. Weryfikacja przed salą

```bash
python manage.py verify_presentation
python manage.py test
```

Oba powinny przejsc bez bledow (2 testy SQL moga byc skipped tylko na SQLite).

## 8. Tryb awaryjny (bez PostgreSQL)

Tylko podglad UI — **nie na obrone DB**:

```bash
# w .env odkomentuj:
# DJANGO_USE_SQLITE=1
python manage.py migrate
python manage.py seed_demo_data --reset
python manage.py runserver
```

Dashboard dziala z fallbackiem ORM; brak procedur/triggerow/widokow SQL.
