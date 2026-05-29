# Scenariusz prezentacji projektu (Systemy Baz Danych)

## 1. Wprowadzenie (2-3 min)
- Cel projektu i zakres CRM.
- Uzasadnienie wyboru Django ORM + PostgreSQL.

## 2. Model danych (4-5 min)
- Pokaz ERD.
- Omówienie encji głównych, słownikowych i audytowych.
- Ograniczenia integralności (`NOT NULL`, `UNIQUE`, `CHECK`, FK).

## 3. Mechanizmy bazy danych (6-8 min)
- Widoki raportowe: `vw_customer_360`, `vw_overdue_payments`, `vw_sales_funnel`.
- Funkcje: wartość klienta i konwersja handlowca.
- Procedury: konwersja leada, utworzenie zamówienia z oferty.
- Triggery: historia statusów, historia rewizji, audyt zmian.

## 4. Bezpieczeństwo (3-4 min)
- Role domenowe i zasada least privilege.
- Ograniczenie dostępu po opiekunie/regionie.
- Maskowanie danych kontaktowych i audyt operacji.

## 5. Wydajność i testy (4-5 min)
- Indeksy i ich uzasadnienie.
- Plan `EXPLAIN ANALYZE`.
- Testy jednostkowe, integracyjne i scenariusze E2E.

## 6. Demo scenariusza biznesowego (4-6 min)

**Przed demo:** zaloguj się jako `manager_north` / `DemoPass123!` (http://127.0.0.1:8000/login/).

1. Dodanie kontrahenta i osoby kontaktowej.
2. Rejestracja aktywności handlowca.
3. Dodanie produktu i pozycji cennika.
4. Rejestracja leada i konwersja leada do szansy.
5. Przygotowanie oferty i utworzenie zamówienia z oferty.
6. Rejestracja płatności i filtr zaległych płatności.
7. Pokaz dashboardu: KPI, lejek sprzedaży, zaległości, aktywności handlowców.

## 7. Checklista wizualna przed prezentacją (2 min)
- Spójne przyciski i odstępy we wszystkich widokach.
- Czytelne tabele i filtry (brak „surowych” list HTML).
- Responsywne zachowanie layoutu dla mniejszych szerokości.
- Komunikaty sukcesu/ostrzeżeń widoczne po akcjach użytkownika.
