# Wydajność i retencja danych

## Tabele krytyczne obciążeniowo
- `crm_activity`
- `crm_salesorder`
- `crm_salesorderitem`
- `crm_lead`
- `crm_salesopportunity`
- `crm_auditlog`
- `crm_offer`
- `crm_offeritem`

## Zaimplementowane indeksy
- `idx_activity_owner_happened_at`
- `idx_salesorder_contractor_ordered_at`
- `idx_salesorderitem_order`
- `idx_lead_owner_status`
- `idx_salesopportunity_owner_stage`
- `idx_auditlog_table_changed_at`
- `idx_offer_contractor_valid_until`
- `idx_offeritem_offer`

## Plan analizy EXPLAIN ANALYZE
1. Lejek sprzedaży (`vw_sales_funnel`).
2. Raport zaległych płatności (`vw_overdue_payments`).
3. Agregacja wartości klienta (`fn_calculate_customer_value`).
4. Konwersja lead -> opportunity (`sp_convert_lead_to_opportunity`).

## Retencja i archiwizacja
- Dane historii i audytu: retencja minimum 5 lat.
- Stare rekordy audytowe przenoszone do tabel archiwalnych w oknie serwisowym.
- Archiwizacja oparta o zakres daty (`changed_at`) i partycjonowanie czasowe.
