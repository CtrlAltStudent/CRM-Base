from django.db import migrations


SQL = """
CREATE INDEX IF NOT EXISTS idx_activity_owner_happened_at
    ON crm_activity (owner_id, happened_at DESC);
CREATE INDEX IF NOT EXISTS idx_salesorder_contractor_ordered_at
    ON crm_salesorder (contractor_id, ordered_at DESC);
CREATE INDEX IF NOT EXISTS idx_salesorderitem_order
    ON crm_salesorderitem (sales_order_id);
CREATE INDEX IF NOT EXISTS idx_lead_owner_status
    ON crm_lead (owner_id, status_id);
CREATE INDEX IF NOT EXISTS idx_salesopportunity_owner_stage
    ON crm_salesopportunity (owner_id, stage);
CREATE INDEX IF NOT EXISTS idx_auditlog_table_changed_at
    ON crm_auditlog (table_name, changed_at DESC);
CREATE INDEX IF NOT EXISTS idx_offer_contractor_valid_until
    ON crm_offer (contractor_id, valid_until DESC);
CREATE INDEX IF NOT EXISTS idx_offeritem_offer
    ON crm_offeritem (offer_id);
"""

REVERSE = """
DROP INDEX IF EXISTS idx_offeritem_offer;
DROP INDEX IF EXISTS idx_offer_contractor_valid_until;
DROP INDEX IF EXISTS idx_auditlog_table_changed_at;
DROP INDEX IF EXISTS idx_salesopportunity_owner_stage;
DROP INDEX IF EXISTS idx_lead_owner_status;
DROP INDEX IF EXISTS idx_salesorderitem_order;
DROP INDEX IF EXISTS idx_salesorder_contractor_ordered_at;
DROP INDEX IF EXISTS idx_activity_owner_happened_at;
"""


class Migration(migrations.Migration):
    dependencies = [("crm", "0003_db_mechanisms")]

    def _forward(apps, schema_editor):
        if schema_editor.connection.vendor != "postgresql":
            return
        with schema_editor.connection.cursor() as cursor:
            cursor.execute(SQL)

    def _backward(apps, schema_editor):
        if schema_editor.connection.vendor != "postgresql":
            return
        with schema_editor.connection.cursor() as cursor:
            cursor.execute(REVERSE)

    operations = [migrations.RunPython(_forward, _backward)]
