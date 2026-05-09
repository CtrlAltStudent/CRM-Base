from django.db import migrations


DB_SQL = """
CREATE OR REPLACE VIEW vw_customer_360 AS
SELECT
    c.id AS contractor_id,
    c.name AS contractor_name,
    COUNT(DISTINCT l.id) AS lead_count,
    COUNT(DISTINCT o.id) AS offer_count,
    COUNT(DISTINCT so.id) AS order_count,
    COALESCE(SUM(p.amount), 0) AS total_payments
FROM crm_contractor c
LEFT JOIN crm_lead l ON l.contractor_id = c.id
LEFT JOIN crm_offer o ON o.contractor_id = c.id
LEFT JOIN crm_salesorder so ON so.contractor_id = c.id
LEFT JOIN crm_payment p ON p.sales_order_id = so.id
GROUP BY c.id, c.name;

CREATE OR REPLACE VIEW vw_overdue_payments AS
SELECT
    p.id AS payment_id,
    so.number AS order_number,
    c.name AS contractor_name,
    p.amount,
    p.due_date
FROM crm_payment p
JOIN crm_salesorder so ON so.id = p.sales_order_id
JOIN crm_contractor c ON c.id = so.contractor_id
WHERE p.paid_at IS NULL AND p.due_date < CURRENT_DATE;

CREATE OR REPLACE VIEW vw_sales_funnel AS
SELECT
    ls.code AS lead_status_code,
    ls.label AS lead_status_label,
    COUNT(l.id) AS lead_count,
    COALESCE(SUM(l.estimated_value), 0) AS estimated_sum
FROM crm_leadstatus ls
LEFT JOIN crm_lead l ON l.status_id = ls.id
GROUP BY ls.code, ls.label
ORDER BY ls.code;

CREATE OR REPLACE FUNCTION fn_calculate_customer_value(contractor_id BIGINT)
RETURNS NUMERIC AS $$
    SELECT COALESCE(SUM(p.amount), 0)
    FROM crm_payment p
    JOIN crm_salesorder so ON so.id = p.sales_order_id
    WHERE so.contractor_id = fn_calculate_customer_value.contractor_id;
$$ LANGUAGE SQL STABLE;

CREATE OR REPLACE FUNCTION fn_sales_rep_conversion_rate(employee_id BIGINT, period_from DATE, period_to DATE)
RETURNS NUMERIC AS $$
    SELECT CASE
        WHEN COUNT(*) = 0 THEN 0
        ELSE ROUND(
            (
                COUNT(*) FILTER (WHERE s.id IS NOT NULL)::NUMERIC
                / COUNT(*)::NUMERIC
            ) * 100, 2
        )
    END
    FROM crm_lead l
    LEFT JOIN crm_salesopportunity s ON s.lead_id = l.id
    WHERE l.owner_id = fn_sales_rep_conversion_rate.employee_id
      AND l.created_at::DATE BETWEEN period_from AND period_to;
$$ LANGUAGE SQL STABLE;

CREATE OR REPLACE PROCEDURE sp_convert_lead_to_opportunity(lead_id BIGINT, employee_id BIGINT)
LANGUAGE plpgsql
AS $$
DECLARE
    lead_row crm_lead%ROWTYPE;
BEGIN
    SELECT * INTO lead_row FROM crm_lead WHERE id = lead_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Lead % not found', lead_id;
    END IF;

    INSERT INTO crm_salesopportunity (
        created_at, updated_at, stage, probability, amount, lead_id, owner_id, created_by_id, updated_by_id
    ) VALUES (
        NOW(), NOW(), 'qualified', 30, lead_row.estimated_value, lead_id, employee_id, NULL, NULL
    )
    ON CONFLICT (lead_id) DO NOTHING;
END;
$$;

CREATE OR REPLACE PROCEDURE sp_create_sales_order_from_offer(offer_id BIGINT)
LANGUAGE plpgsql
AS $$
DECLARE
    offer_row crm_offer%ROWTYPE;
    draft_status_id BIGINT;
    new_order_id BIGINT;
BEGIN
    SELECT * INTO offer_row FROM crm_offer WHERE id = offer_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Offer % not found', offer_id;
    END IF;

    SELECT id INTO draft_status_id FROM crm_orderstatus WHERE code = 'draft' LIMIT 1;
    IF draft_status_id IS NULL THEN
        RAISE EXCEPTION 'Order status draft not found';
    END IF;

    INSERT INTO crm_salesorder (
        created_at, updated_at, number, ordered_at, contractor_id, offer_id, owner_id, status_id, created_by_id, updated_by_id
    ) VALUES (
        NOW(), NOW(), CONCAT('SO-', offer_row.id, '-', EXTRACT(EPOCH FROM NOW())::BIGINT), CURRENT_DATE,
        offer_row.contractor_id, offer_row.id, offer_row.owner_id, draft_status_id, NULL, NULL
    )
    RETURNING id INTO new_order_id;

    INSERT INTO crm_salesorderitem (
        created_at, updated_at, quantity, unit_price_net, product_id, sales_order_id, created_by_id, updated_by_id
    )
    SELECT NOW(), NOW(), oi.quantity, oi.unit_price_net, oi.product_id, new_order_id, NULL, NULL
    FROM crm_offeritem oi
    WHERE oi.offer_id = offer_id;
END;
$$;

CREATE OR REPLACE FUNCTION trg_fn_lead_status_history()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NEW.status_id IS DISTINCT FROM OLD.status_id THEN
        INSERT INTO crm_leadstatushistory (lead_id, old_status_id, new_status_id, changed_at, changed_by_id)
        VALUES (NEW.id, OLD.status_id, NEW.status_id, NOW(), NEW.updated_by_id);
    END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION trg_fn_offer_revision_history()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NEW.revision IS DISTINCT FROM OLD.revision THEN
        INSERT INTO crm_offerrevisionhistory (offer_id, old_revision, new_revision, changed_at, changed_by_id)
        VALUES (NEW.id, OLD.revision, NEW.revision, NOW(), NEW.updated_by_id);
    END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION trg_fn_audit_log_crm()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        INSERT INTO crm_auditlog (table_name, operation, row_pk, changed_at, changed_by_id, payload)
        VALUES (TG_TABLE_NAME, TG_OP, OLD.id::TEXT, NOW(), NULL, to_jsonb(OLD));
        RETURN OLD;
    ELSE
        INSERT INTO crm_auditlog (table_name, operation, row_pk, changed_at, changed_by_id, payload)
        VALUES (TG_TABLE_NAME, TG_OP, NEW.id::TEXT, NOW(), NEW.updated_by_id, to_jsonb(NEW));
        RETURN NEW;
    END IF;
END;
$$;

DROP TRIGGER IF EXISTS trg_lead_status_history ON crm_lead;
CREATE TRIGGER trg_lead_status_history
AFTER UPDATE ON crm_lead
FOR EACH ROW EXECUTE FUNCTION trg_fn_lead_status_history();

DROP TRIGGER IF EXISTS trg_offer_revision_history ON crm_offer;
CREATE TRIGGER trg_offer_revision_history
AFTER UPDATE ON crm_offer
FOR EACH ROW EXECUTE FUNCTION trg_fn_offer_revision_history();

DROP TRIGGER IF EXISTS trg_audit_log_crm_lead ON crm_lead;
CREATE TRIGGER trg_audit_log_crm_lead
AFTER INSERT OR UPDATE OR DELETE ON crm_lead
FOR EACH ROW EXECUTE FUNCTION trg_fn_audit_log_crm();

DROP TRIGGER IF EXISTS trg_audit_log_crm_offer ON crm_offer;
CREATE TRIGGER trg_audit_log_crm_offer
AFTER INSERT OR UPDATE OR DELETE ON crm_offer
FOR EACH ROW EXECUTE FUNCTION trg_fn_audit_log_crm();

DROP TRIGGER IF EXISTS trg_audit_log_crm_order ON crm_salesorder;
CREATE TRIGGER trg_audit_log_crm_order
AFTER INSERT OR UPDATE OR DELETE ON crm_salesorder
FOR EACH ROW EXECUTE FUNCTION trg_fn_audit_log_crm();
"""

REVERSE_SQL = """
DROP TRIGGER IF EXISTS trg_audit_log_crm_order ON crm_salesorder;
DROP TRIGGER IF EXISTS trg_audit_log_crm_offer ON crm_offer;
DROP TRIGGER IF EXISTS trg_audit_log_crm_lead ON crm_lead;
DROP TRIGGER IF EXISTS trg_offer_revision_history ON crm_offer;
DROP TRIGGER IF EXISTS trg_lead_status_history ON crm_lead;
DROP FUNCTION IF EXISTS trg_fn_audit_log_crm();
DROP FUNCTION IF EXISTS trg_fn_offer_revision_history();
DROP FUNCTION IF EXISTS trg_fn_lead_status_history();
DROP PROCEDURE IF EXISTS sp_create_sales_order_from_offer(BIGINT);
DROP PROCEDURE IF EXISTS sp_convert_lead_to_opportunity(BIGINT, BIGINT);
DROP FUNCTION IF EXISTS fn_sales_rep_conversion_rate(BIGINT, DATE, DATE);
DROP FUNCTION IF EXISTS fn_calculate_customer_value(BIGINT);
DROP VIEW IF EXISTS vw_sales_funnel;
DROP VIEW IF EXISTS vw_overdue_payments;
DROP VIEW IF EXISTS vw_customer_360;
"""


class Migration(migrations.Migration):
    dependencies = [("crm", "0002_seed_dictionaries")]
    def _forward(apps, schema_editor):
        if schema_editor.connection.vendor != "postgresql":
            return
        with schema_editor.connection.cursor() as cursor:
            cursor.execute(DB_SQL)

    def _backward(apps, schema_editor):
        if schema_editor.connection.vendor != "postgresql":
            return
        with schema_editor.connection.cursor() as cursor:
            cursor.execute(REVERSE_SQL)

    operations = [migrations.RunPython(_forward, _backward)]
