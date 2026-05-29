from datetime import date, datetime, timedelta
from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from crm.models import (
    Activity,
    ActivityType,
    ContactPerson,
    Contractor,
    Employee,
    Lead,
    LeadStatus,
    Offer,
    OfferItem,
    OrderStatus,
    Payment,
    PriceList,
    Product,
    SalesOpportunity,
    SalesOrder,
    SalesOrderItem,
)


class Command(BaseCommand):
    help = "Create demo dataset for chemistry sales CRM."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing transactional data before seeding demo data.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            self._reset_transactional_data()

        statuses = self._ensure_dictionaries()
        employees = self._ensure_users_and_employees()
        contractors = self._ensure_contractors(employees)
        contacts = self._ensure_contacts(contractors)
        products = self._ensure_products()
        self._ensure_prices(products)
        leads = self._ensure_leads(statuses, contractors, contacts, employees)
        opportunities = self._ensure_opportunities(leads, employees)
        offers = self._ensure_offers(contractors, opportunities, employees)
        self._ensure_offer_items(offers, products)
        orders = self._ensure_orders(offers, contractors, employees, statuses["order_status"])
        self._ensure_order_items(orders, products)
        self._ensure_payments(orders)
        self._ensure_activities(contractors, employees, statuses["activity_type"])

        self.stdout.write(self.style.SUCCESS("Demo data for chemistry CRM is ready."))

    def _reset_transactional_data(self):
        Payment.objects.all().delete()
        SalesOrderItem.objects.all().delete()
        SalesOrder.objects.all().delete()
        OfferItem.objects.all().delete()
        Offer.objects.all().delete()
        SalesOpportunity.objects.all().delete()
        Lead.objects.all().delete()
        Activity.objects.all().delete()
        ContactPerson.objects.all().delete()
        Contractor.objects.all().delete()
        PriceList.objects.all().delete()
        Product.objects.all().delete()

    def _ensure_dictionaries(self):
        lead_map = {
            "new": "Nowy lead",
            "qualified": "Potencjal sprzedazowy",
            "won": "Sukces - zakonczony sprzedaza",
            "lost": "Utracony lead",
            "future_potential": "Potencjal na przyszlosc",
        }
        order_map = {
            "draft": "Robocze",
            "confirmed": "Potwierdzone",
            "completed": "Zrealizowane",
            "cancelled": "Anulowane",
        }
        activity_map = {
            "call": "Telefon",
            "meeting": "Spotkanie",
            "email": "Email",
            "task": "Zadanie",
        }

        lead_statuses = {}
        for code, label in lead_map.items():
            lead_statuses[code], _ = LeadStatus.objects.update_or_create(code=code, defaults={"label": label})

        order_statuses = {}
        for code, label in order_map.items():
            order_statuses[code], _ = OrderStatus.objects.update_or_create(code=code, defaults={"label": label})

        activity_types = {}
        for code, label in activity_map.items():
            activity_types[code], _ = ActivityType.objects.update_or_create(code=code, defaults={"label": label})

        return {"lead_status": lead_statuses, "order_status": order_statuses, "activity_type": activity_types}

    def _ensure_users_and_employees(self):
        users_data = [
            ("admin_chem", "Admin", "PL-CENTRAL"),
            ("manager_north", "Sales Manager", "PL-NORTH"),
            ("rep_north_1", "Sales Rep", "PL-NORTH"),
            ("rep_south_1", "Sales Rep", "PL-SOUTH"),
            ("finance_1", "Finance", "PL-CENTRAL"),
            ("backoffice_1", "Back Office", "PL-CENTRAL"),
        ]
        employees = {}
        for username, role, region in users_data:
            user, _ = User.objects.get_or_create(username=username, defaults={"email": f"{username}@chemtrade.pl"})
            user.set_password("DemoPass123!")
            user.first_name = username.split("_")[0].title()
            user.last_name = username.split("_")[-1].title()
            user.is_staff = role == "Admin"
            user.is_superuser = role == "Admin"
            user.save()
            group, _ = Group.objects.get_or_create(name=role)
            user.groups.set([group])
            employee, _ = Employee.objects.update_or_create(
                user=user,
                defaults={"role": role, "region": region, "is_active": True},
            )
            employees[username] = employee
        return employees

    def _ensure_contractors(self, employees):
        contractor_data = [
            ("LaborChem Polska", "5260010101", "PL-NORTH", employees["rep_north_1"]),
            ("AquaPure Industry", "5260010102", "PL-NORTH", employees["rep_north_1"]),
            ("AgroClean Solutions", "5260010103", "PL-SOUTH", employees["rep_south_1"]),
            ("MedLab Serwis", "5260010104", "PL-CENTRAL", employees["manager_north"]),
            ("TechSurface Coatings", "5260010105", "PL-SOUTH", employees["rep_south_1"]),
        ]
        contractors = {}
        for name, tax_id, region, owner in contractor_data:
            contractor, _ = Contractor.objects.update_or_create(
                tax_id=tax_id,
                defaults={"name": name, "region": region, "owner": owner, "is_active": True},
            )
            contractors[name] = contractor
        return contractors

    def _ensure_contacts(self, contractors):
        contact_data = [
            ("LaborChem Polska", "Anna Wysocka", "anna.wysocka@laborchem.pl", "501100101", "Kierownik Zakupow"),
            ("AquaPure Industry", "Marek Biel", "marek.biel@aquapure.pl", "501100102", "Inzynier Procesu"),
            ("AgroClean Solutions", "Katarzyna Noga", "k.noga@agroclean.pl", "501100103", "Dyrektor Produkcji"),
            ("MedLab Serwis", "Piotr Kania", "piotr.kania@medlab.pl", "501100104", "Zakupy"),
            ("TechSurface Coatings", "Ewa Krol", "ewa.krol@techsurface.pl", "501100105", "Manager RnD"),
        ]
        contacts = {}
        for contractor_name, full_name, email, phone, position in contact_data:
            contractor = contractors[contractor_name]
            contact, _ = ContactPerson.objects.update_or_create(
                contractor=contractor,
                email=email,
                defaults={"full_name": full_name, "phone": phone, "position": position},
            )
            contacts[(contractor_name, full_name)] = contact
        return contacts

    def _ensure_products(self):
        product_data = [
            ("CHEM-ACID-001", "Kwas fosforowy 75%", "kg"),
            ("CHEM-ALK-010", "Soda kaustyczna perlowa", "kg"),
            ("CHEM-SOLV-021", "Rozpuszczalnik przemyslowy X21", "l"),
            ("CHEM-DES-030", "Srodek dezynfekujacy C30", "l"),
            ("CHEM-COAT-040", "Dodatek do powlok C40", "kg"),
        ]
        products = {}
        for sku, name, unit in product_data:
            product, _ = Product.objects.update_or_create(
                sku=sku,
                defaults={"name": name, "unit": unit, "is_active": True},
            )
            products[sku] = product
        return products

    def _ensure_prices(self, products):
        today = date.today()
        price_data = [
            ("CHEM-ACID-001", Decimal("4.80")),
            ("CHEM-ALK-010", Decimal("5.60")),
            ("CHEM-SOLV-021", Decimal("12.50")),
            ("CHEM-DES-030", Decimal("9.90")),
            ("CHEM-COAT-040", Decimal("18.20")),
        ]
        for sku, price in price_data:
            PriceList.objects.update_or_create(
                product=products[sku],
                valid_from=today - timedelta(days=30),
                defaults={"valid_to": None, "price_net": price},
            )

    def _ensure_leads(self, statuses, contractors, contacts, employees):
        lead_data = [
            (
                "LaborChem Polska",
                "Anna Wysocka",
                employees["rep_north_1"],
                statuses["lead_status"]["qualified"],
                "Dostawy kwasu fosforowego dla linii produkcyjnej",
                "Referral",
                Decimal("45000.00"),
                date.today() + timedelta(days=21),
            ),
            (
                "AquaPure Industry",
                "Marek Biel",
                employees["rep_north_1"],
                statuses["lead_status"]["new"],
                "Chemia do uzdatniania wody - pilotaż",
                "Website",
                Decimal("28000.00"),
                date.today() + timedelta(days=35),
            ),
            (
                "AgroClean Solutions",
                "Katarzyna Noga",
                employees["rep_south_1"],
                statuses["lead_status"]["future_potential"],
                "Srodki dezynfekujace na kolejny sezon",
                "Cold call",
                Decimal("22000.00"),
                date.today() + timedelta(days=75),
            ),
            (
                "MedLab Serwis",
                "Piotr Kania",
                employees["manager_north"],
                statuses["lead_status"]["won"],
                "Stala dostawa rozpuszczalnika X21",
                "Existing customer",
                Decimal("68000.00"),
                date.today() + timedelta(days=10),
            ),
            (
                "TechSurface Coatings",
                "Ewa Krol",
                employees["rep_south_1"],
                statuses["lead_status"]["lost"],
                "Dodatek do powlok - projekt C40",
                "Trade fair",
                Decimal("39000.00"),
                date.today() + timedelta(days=14),
            ),
        ]
        leads = {}
        for contractor_name, contact_name, owner, status, title, source, value, close_date in lead_data:
            lead, _ = Lead.objects.update_or_create(
                title=title,
                defaults={
                    "contractor": contractors[contractor_name],
                    "contact_person": contacts[(contractor_name, contact_name)],
                    "owner": owner,
                    "status": status,
                    "source": source,
                    "estimated_value": value,
                    "expected_close_date": close_date,
                },
            )
            leads[title] = lead
        return leads

    def _ensure_opportunities(self, leads, employees):
        opportunities = {}
        opp_data = [
            ("Dostawy kwasu fosforowego dla linii produkcyjnej", "Negotiation", 60, Decimal("45000.00"), employees["rep_north_1"]),
            ("Stala dostawa rozpuszczalnika X21", "Closing", 90, Decimal("68000.00"), employees["manager_north"]),
        ]
        for lead_title, stage, probability, amount, owner in opp_data:
            opp, _ = SalesOpportunity.objects.update_or_create(
                lead=leads[lead_title],
                defaults={"owner": owner, "stage": stage, "probability": probability, "amount": amount},
            )
            opportunities[lead_title] = opp
        return opportunities

    def _ensure_offers(self, contractors, opportunities, employees):
        offers = {}
        today = date.today()
        offer_data = [
            ("OFF-CHEM-2026-001", contractors["LaborChem Polska"], employees["rep_north_1"], opportunities["Dostawy kwasu fosforowego dla linii produkcyjnej"], 1, today + timedelta(days=21)),
            ("OFF-CHEM-2026-002", contractors["MedLab Serwis"], employees["manager_north"], opportunities["Stala dostawa rozpuszczalnika X21"], 2, today + timedelta(days=14)),
        ]
        for number, contractor, owner, opportunity, revision, valid_until in offer_data:
            offer, _ = Offer.objects.update_or_create(
                number=number,
                defaults={
                    "contractor": contractor,
                    "owner": owner,
                    "opportunity": opportunity,
                    "revision": revision,
                    "valid_until": valid_until,
                },
            )
            offers[number] = offer
        return offers

    def _ensure_offer_items(self, offers, products):
        item_data = [
            ("OFF-CHEM-2026-001", "CHEM-ACID-001", Decimal("5000.00"), Decimal("4.70")),
            ("OFF-CHEM-2026-001", "CHEM-ALK-010", Decimal("3000.00"), Decimal("5.50")),
            ("OFF-CHEM-2026-002", "CHEM-SOLV-021", Decimal("1500.00"), Decimal("12.20")),
        ]
        for offer_no, sku, qty, price in item_data:
            OfferItem.objects.update_or_create(
                offer=offers[offer_no],
                product=products[sku],
                defaults={"quantity": qty, "unit_price_net": price},
            )

    def _ensure_orders(self, offers, contractors, employees, order_statuses):
        today = date.today()
        orders = {}
        order_data = [
            ("SO-CHEM-2026-101", contractors["MedLab Serwis"], employees["manager_north"], order_statuses["confirmed"], offers["OFF-CHEM-2026-002"], today - timedelta(days=9)),
            ("SO-CHEM-2026-102", contractors["LaborChem Polska"], employees["rep_north_1"], order_statuses["draft"], offers["OFF-CHEM-2026-001"], today - timedelta(days=2)),
        ]
        for number, contractor, owner, status, offer, ordered_at in order_data:
            order, _ = SalesOrder.objects.update_or_create(
                number=number,
                defaults={
                    "contractor": contractor,
                    "owner": owner,
                    "status": status,
                    "offer": offer,
                    "ordered_at": ordered_at,
                },
            )
            orders[number] = order
        return orders

    def _ensure_order_items(self, orders, products):
        item_data = [
            ("SO-CHEM-2026-101", "CHEM-SOLV-021", Decimal("1200.00"), Decimal("12.10")),
            ("SO-CHEM-2026-102", "CHEM-ACID-001", Decimal("2500.00"), Decimal("4.70")),
        ]
        for order_no, sku, qty, price in item_data:
            SalesOrderItem.objects.update_or_create(
                sales_order=orders[order_no],
                product=products[sku],
                defaults={"quantity": qty, "unit_price_net": price},
            )

    def _ensure_payments(self, orders):
        today = date.today()
        payment_data = [
            (orders["SO-CHEM-2026-101"], Decimal("14520.00"), today - timedelta(days=4), None),
            (orders["SO-CHEM-2026-102"], Decimal("11750.00"), today + timedelta(days=10), None),
        ]
        for order, amount, due_date, paid_at in payment_data:
            Payment.objects.update_or_create(
                sales_order=order,
                amount=amount,
                due_date=due_date,
                defaults={"paid_at": paid_at},
            )

    def _ensure_activities(self, contractors, employees, activity_types):
        now = timezone.now()
        activity_data = [
            (employees["rep_north_1"], contractors["LaborChem Polska"], activity_types["meeting"], now - timedelta(days=2), "Spotkanie techniczne dot. parametrow kwasu."),
            (employees["rep_north_1"], contractors["AquaPure Industry"], activity_types["call"], now - timedelta(days=5), "Telefon follow-up po wyslaniu probki."),
            (employees["rep_south_1"], contractors["AgroClean Solutions"], activity_types["email"], now - timedelta(days=1), "Mail z oferta sezonowa i cennikiem."),
            (employees["manager_north"], contractors["MedLab Serwis"], activity_types["task"], now - timedelta(days=3), "Przygotowac aneks do umowy ramowej."),
            (employees["rep_south_1"], contractors["TechSurface Coatings"], activity_types["meeting"], now - timedelta(days=7), "Prezentacja dodatku C40 dla RnD."),
        ]
        for owner, contractor, act_type, happened_at, notes in activity_data:
            Activity.objects.update_or_create(
                owner=owner,
                contractor=contractor,
                activity_type=act_type,
                happened_at=happened_at,
                defaults={"notes": notes},
            )
