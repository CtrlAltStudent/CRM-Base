from django.db import connection
from django.test import TestCase


class SqlMechanismsSmokeTests(TestCase):
    def test_views_exist_on_postgresql(self):
        if connection.vendor != "postgresql":
            self.skipTest("PostgreSQL-specific test")
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM vw_sales_funnel LIMIT 1;")
            cursor.fetchall()

    def test_functions_exist_on_postgresql(self):
        if connection.vendor != "postgresql":
            self.skipTest("PostgreSQL-specific test")
        with connection.cursor() as cursor:
            cursor.execute("SELECT proname FROM pg_proc WHERE proname = 'fn_calculate_customer_value';")
            self.assertIsNotNone(cursor.fetchone())
