from django.core.management.base import BaseCommand
from django.db import connection

from crm.models import Contractor, Lead


class Command(BaseCommand):
    help = "Verify that CRM-Base is ready for presentation (DB objects + demo data)."

    def handle(self, *args, **options):
        errors = []
        warnings = []

        vendor = connection.vendor
        self.stdout.write(f"Database engine: {vendor}")

        if vendor != "postgresql":
            warnings.append(
                "Uzywasz SQLite — widoki/procedury/triggery SQL nie sa aktywne. "
                "Do obrony uruchom na PostgreSQL (bez DJANGO_USE_SQLITE=1)."
            )
        else:
            required_views = ["vw_sales_funnel", "vw_overdue_payments", "vw_customer_360"]
            with connection.cursor() as cursor:
                for view in required_views:
                    cursor.execute(
                        "SELECT 1 FROM information_schema.views WHERE table_schema = 'public' AND table_name = %s;",
                        [view],
                    )
                    if not cursor.fetchone():
                        errors.append(f"Brak widoku: {view}")

                for obj_name, obj_kind in [
                    ("fn_calculate_customer_value", "f"),
                    ("fn_sales_rep_conversion_rate", "f"),
                    ("sp_convert_lead_to_opportunity", "p"),
                    ("sp_create_sales_order_from_offer", "p"),
                ]:
                    cursor.execute(
                        "SELECT 1 FROM pg_proc WHERE proname = %s;",
                        [obj_name],
                    )
                    if not cursor.fetchone():
                        errors.append(f"Brak obiektu SQL: {obj_name}")

        if Contractor.objects.count() == 0:
            errors.append("Brak kontrahentow — uruchom: python manage.py seed_demo_data --reset")
        if Lead.objects.count() == 0:
            warnings.append("Brak leadow — uruchom seed_demo_data --reset")

        for warning in warnings:
            self.stdout.write(self.style.WARNING(f"UWAGA: {warning}"))
        for error in errors:
            self.stdout.write(self.style.ERROR(f"BLAD: {error}"))

        if errors:
            self.stdout.write(self.style.ERROR("Projekt NIE jest gotowy do prezentacji DB."))
            raise SystemExit(1)

        self.stdout.write(self.style.SUCCESS("Projekt gotowy do prezentacji (aplikacja + warstwa DB)."))
