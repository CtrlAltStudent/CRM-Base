-- CRM-Base: zapytania do Query Tool w pgAdmin (prezentacja warstwy DB)
-- Baza: crm_base | Schemat: public

-- === 1. Widoki raportowe (wymaganie projektu) ===
SELECT * FROM vw_sales_funnel;
SELECT * FROM vw_overdue_payments LIMIT 20;
SELECT * FROM vw_customer_360 LIMIT 10;

-- === 2. Funkcje ===
-- Wartosc klienta (podmien ID po: SELECT id, name FROM crm_contractor LIMIT 5;)
SELECT fn_calculate_customer_value(1);

-- Konwersja handlowca (employee_id z crm_employee)
SELECT fn_sales_rep_conversion_rate(1, '2025-01-01', CURRENT_DATE);

-- === 3. Historia i audyt (po zmianie w UI Django) ===
SELECT * FROM crm_leadstatushistory ORDER BY changed_at DESC LIMIT 10;
SELECT * FROM crm_offerrevisionhistory ORDER BY changed_at DESC LIMIT 10;
SELECT * FROM crm_auditlog ORDER BY changed_at DESC LIMIT 15;

-- === 4. Procedury (UWAGA: modyfikuja dane — uruchom na koncu demo) ===
-- CALL sp_convert_lead_to_opportunity(<lead_id>, <employee_id>);
-- CALL sp_create_sales_order_from_offer(<offer_id>);

-- === 5. Wydajnosc (opcjonalnie na pytanie prowadzacego) ===
EXPLAIN ANALYZE SELECT * FROM vw_overdue_payments;

-- === 6. Podglad tabel glownych ===
SELECT COUNT(*) AS contractors FROM crm_contractor;
SELECT COUNT(*) AS leads FROM crm_lead;
SELECT COUNT(*) AS orders FROM crm_salesorder;
SELECT COUNT(*) AS payments FROM crm_payment;
