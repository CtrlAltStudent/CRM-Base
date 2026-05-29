# pgAdmin — prezentacja warstwy bazodanowej CRM-Base

## Wymagania

- PostgreSQL 14+ z baza `crm_base` (po `migrate` + `seed_demo_data`)
- pgAdmin 4 (instalowany z PostgreSQL na Windows lub `pgadmin4` na Ubuntu)

## Podlaczenie (nowy laptop)

1. Uruchom PostgreSQL (usluga musi dzialac).
2. pgAdmin → **Register → Server**:
   - **Name:** `CRM-Base local`
   - **Host:** `localhost`
   - **Port:** `5432`
   - **Username / Password:** jak w pliku `.env` (`POSTGRES_USER`, `POSTGRES_PASSWORD`)
3. Rozwin: **Databases → crm_base → Schemas → public**

## Diagram ERD

1. Prawy klik na **crm_base**
2. **Generate ERD** (lub *ERD For Database*)
3. Wybierz schemat `public`, tabele `crm_*` (+ opcjonalnie `auth_user`)
4. Eksportuj PNG do slajdu obrony

## Query Tool — gotowe zapytania

Plik: [demo_queries.sql](demo_queries.sql)

Otwarcie: prawy klik **crm_base** → **Query Tool** → wklej zapytania z pliku.

Kolejnosc na obronie:

1. `vw_sales_funnel`, `vw_overdue_payments` — warstwa raportowa
2. `crm_leadstatushistory`, `crm_auditlog` — triggery po zmianie w UI
3. `fn_calculate_customer_value` — funkcja
4. (opcjonalnie) `EXPLAIN ANALYZE` na widoku zaleglosci

## Gdzie szukac obiektow w drzewie

| Obiekt | Lokalizacja w pgAdmin |
|--------|------------------------|
| Tabele | Schemas → public → Tables |
| Widoki | Schemas → public → Views |
| Funkcje | Schemas → public → Functions |
| Procedury | Schemas → public → Procedures (lub Functions) |
| Triggery | Tables → np. crm_lead → Triggers |

## Procedury a UI

Aplikacja Django wywoluje te same procedury co w SQL:

- Konwersja leada: przycisk **Konwertuj** na liscie leadow
- Zamowienie z oferty: akcja na liscie ofert

Po kliknieciu sprawdz w pgAdmin wpisy w `crm_salesopportunity` / `crm_salesorder`.

## Typowe problemy

| Problem | Rozwiazanie |
|---------|-------------|
| Brak widokow | `python manage.py migrate` na PostgreSQL (nie SQLite) |
| Brak tabel | `python manage.py migrate` |
| Pusta baza | `python manage.py seed_demo_data --reset` |
| Nie laczy sie | Sprawdz haslo w `.env` i w pgAdmin |
| `CALL` nie dziala | PostgreSQL 11+; uzyj Query Tool, nie starego psql bez procedur |

Weryfikacja jednym poleceniem:

```bash
python manage.py verify_presentation
```
