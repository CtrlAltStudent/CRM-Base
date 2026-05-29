# Skan projektu — znalezione problemy i status

Data skanu: 2026-05-29

## Naprawione w tej iteracji

| Problem | Wplyw | Rozwiazanie |
|---------|-------|-------------|
| Brak logowania w UI | Przyciski „Nowy…” ukryte bez sesji | `/login/`, konta demo w seed |
| Seed nie przypisywal grup Django | Role zawsze „Guest” / fallback | `user.groups.set([role])` w `seed_demo_data` |
| Haslo demo tylko przy pierwszym create | Po re-seed stare haslo | `set_password` przy kazdym seedzie |
| Brak instrukcji po `git clone` | Trudny start na obcym laptopie | `docs/QUICKSTART.md`, skrypty `scripts/setup_*` |
| Brak weryfikacji PostgreSQL | Nie wiadomo czy DB gotowa | `manage.py verify_presentation` |
| Konwersja leada z `employee_id=1` | Blad przy innych ID | Uzywa `obj.owner_id` |
| Brak `.env.example` | Niejasna konfiguracja | `.env.example` + `python-dotenv` |

## Znane ograniczenia (swiadome, do obrony)

| Temat | Opis | Co powiedziec na obronie |
|-------|------|--------------------------|
| Security w DB | Brak RLS/polityk PostgreSQL | Enforcement w aplikacji (`crm/security.py`) |
| Maskowanie kontaktow | Funkcja jest, UI nie maskuje jeszcze | Plan rozszerzenia widokow |
| Wydajnosc | Brak zalaczonych EXPLAIN | Indeksy w migracji 0004; zapytanie w `demo_queries.sql` |
| TLS / szyfrowane backupy | Infrastruktura, nie kod | Opis w dokumentacji retencji |
| SQLite | Brak widokow/procedur SQL | Tylko tryb awaryjny UI; obrona na PostgreSQL |

## Testy

```bash
python manage.py test          # 9 testow, OK (2 skipped na SQLite)
python manage.py verify_presentation   # wymaga PostgreSQL do pelnego OK
```

## Checklist przed wrzuceniem na Git

- [ ] `.env` nie jest w repozytorium (jest w `.gitignore`)
- [ ] `.env.example` jest w repozytorium
- [ ] Na laptopie prezentacyjnym: PostgreSQL + `setup_presentation` + `verify_presentation` = OK
