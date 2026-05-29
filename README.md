# CRM-Base

CRM-Base to projekt systemu CRM dla firmy handlowo-dystrybucyjnej (scenariusz demo: dystrybucja chemii), z naciskiem na warstwę bazodanową:
- model relacyjny i integralność,
- historia zmian i audyt,
- bezpieczeństwo i role,
- wydajność i raportowanie.

Projekt został przygotowany pod przedmiot **Systemy Baz Danych**.

### Prezentacja na nowym laptopie (po `git clone`)

1. Zainstaluj **Python 3.13+** i **PostgreSQL 14+** (+ pgAdmin).
2. Skopiuj `.env.example` → `.env` i ustaw hasło PostgreSQL.
3. Uruchom skrypt setup:
   - Windows: `.\scripts\setup_presentation.ps1`
   - Linux: `./scripts/setup_presentation.sh`
4. `python manage.py runserver` → http://127.0.0.1:8000/login/ (`manager_north` / `DemoPass123!`)

Szczegóły: **[docs/QUICKSTART.md](docs/QUICKSTART.md)** | pgAdmin: **[docs/PGADMIN_PREZENTACJA.md](docs/PGADMIN_PREZENTACJA.md)**

---

## 1. Zakres funkcjonalny

- kontrahenci i osoby kontaktowe,
- leady i szanse sprzedaży,
- oferty i rewizje ofert,
- zamówienia i pozycje zamówień,
- płatności i należności,
- aktywności handlowców,
- produkty i cennik,
- dashboard KPI + raporty operacyjne.

---

## 2. Stos technologiczny

- Python 3.13
- Django 6
- PostgreSQL 14+ (docelowa baza pod prezentację)
- SQLite (szybkie uruchomienie lokalne)
- SQL w migracjach: widoki, funkcje, procedury, triggery

---

## 3. Struktura projektu

- `core/` - konfiguracja Django (`settings`, `urls`, `wsgi`, `asgi`)
- `crm/` - modele, formularze, widoki, routing, logika bezpieczeństwa
- `crm/migrations/` - schema + mechanizmy SQL
- `crm/management/commands/seed_demo_data.py` - generator danych demo
- `templates/` - szablony panelu
- `static/css/app.css` - styl aplikacji
- `docs/` - ERD, wydajność, scenariusz prezentacji

---

## 4. Wymagania

### Minimalne
- Python 3.13+
- pip

### Pod pełną demonstrację DB
- PostgreSQL 14+
- konto DB z uprawnieniami do tworzenia obiektów (tabele, widoki, funkcje, procedury, triggery)

---

## 5. Uruchomienie - Windows (PowerShell)

```powershell
cd "c:\Users\mskaw\Desktop\CRM-Base"
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Opcja A: szybki start na SQLite

```powershell
$env:DJANGO_USE_SQLITE="1"
python manage.py migrate
python manage.py seed_demo_data --reset
python manage.py runserver
```

### Opcja B: pełny tryb na PostgreSQL

```powershell
Remove-Item Env:DJANGO_USE_SQLITE -ErrorAction SilentlyContinue
$env:POSTGRES_DB="crm_base"
$env:POSTGRES_USER="postgres"
$env:POSTGRES_PASSWORD="twoje_haslo"
$env:POSTGRES_HOST="localhost"
$env:POSTGRES_PORT="5432"

python manage.py migrate
python manage.py seed_demo_data --reset
python manage.py runserver
```

---

## 6. Uruchomienie - Ubuntu (laptop do prezentacji)

### 6.1 Instalacja pakietów systemowych

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip libpq-dev postgresql postgresql-contrib
```

### 6.2 Klon projektu i środowisko

```bash
git clone https://github.com/CtrlAltStudent/CRM-Base.git
cd CRM-Base
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 6.3 Konfiguracja PostgreSQL (przykład)

```bash
sudo -u postgres psql -c "CREATE DATABASE crm_base;"
sudo -u postgres psql -c "CREATE USER crm_user WITH PASSWORD 'crm_pass';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE crm_base TO crm_user;"
```

### 6.4 Uruchomienie aplikacji

```bash
export POSTGRES_DB=crm_base
export POSTGRES_USER=crm_user
export POSTGRES_PASSWORD=crm_pass
export POSTGRES_HOST=localhost
export POSTGRES_PORT=5432

python manage.py migrate
python manage.py seed_demo_data --reset
python manage.py runserver 0.0.0.0:8000
```

Otwórz: `http://127.0.0.1:8000/`

---

## 7. Dane demo

Komenda:

```bash
python manage.py seed_demo_data --reset
```

Tworzy:
- pracowników i role,
- kontrahentów + kontakty,
- produkty + cennik,
- leady, szanse, oferty, zamówienia, płatności,
- aktywności handlowców.

Uwaga: `--reset` czyści dane transakcyjne i tworzy je od nowa.

### Konta demo (logowanie w panelu)

Hasło dla wszystkich użytkowników: **`DemoPass123!`**

| Login | Rola |
|-------|------|
| `manager_north` | Sales Manager (zalecany do demo z edycją) |
| `rep_north_1` | Sales Rep |
| `admin_chem` | Admin (+ Django `/admin/`) |
| `finance_1` | Finance |

Weryfikacja gotowości do obrony:

```bash
python manage.py verify_presentation
```

---

## 8. Testy i kontrola jakości

```bash
python manage.py check
python manage.py test
```

SQLite jest wspierany do szybkich testów UI, ale pełna warstwa SQL (procedury/triggery/funkcje) jest docelowo prezentowana na PostgreSQL.

---

## 9. Kluczowe elementy bazodanowe

### Widoki
- `vw_customer_360`
- `vw_overdue_payments`
- `vw_sales_funnel`

### Funkcje
- `fn_calculate_customer_value(contractor_id)`
- `fn_sales_rep_conversion_rate(employee_id, period_from, period_to)`

### Procedury
- `sp_convert_lead_to_opportunity(lead_id, employee_id)`
- `sp_create_sales_order_from_offer(offer_id)`

### Triggery
- `trg_lead_status_history`
- `trg_offer_revision_history`
- `trg_audit_log_crm_*`

---

## 10. Moduły UI

- `Dashboard` - KPI, lejek, zaległe płatności, aktywności handlowców
- `Kontrahenci` i `Kontakty`
- `Aktywności`
- `Produkty` i `Cennik`
- `Leady`, `Oferty`, `Zamówienia`, `Płatności`

---

## 11. Najczęstsze problemy

### CSS się nie ładuje
- sprawdź `http://127.0.0.1:8000/static/css/app.css`
- zrób twarde odświeżenie (`Ctrl+F5`)
- upewnij się, że serwer uruchamiasz z katalogu projektu

### Dashboard pokazuje błąd widoków SQL
- na SQLite to normalne bez pełnej warstwy PostgreSQL; projekt ma fallback
- do pełnej demonstracji uruchom na PostgreSQL

### Brak danych na dashboardzie
- uruchom: `python manage.py seed_demo_data --reset`

---

## 12. Dokumentacja

- [Szybki start / prezentacja](docs/QUICKSTART.md)
- [pgAdmin na obronie](docs/PGADMIN_PREZENTACJA.md)
- [Zapytania SQL do demo](docs/demo_queries.sql)
- [Model ERD](docs/ERD.md)
- [Wydajność i retencja](docs/PERFORMANCE_AND_RETENTION.md)
- [Scenariusz prezentacji](docs/PRESENTATION_SCENARIO.md)
