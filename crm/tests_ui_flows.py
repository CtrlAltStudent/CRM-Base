from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import PriceListForm
from .models import ActivityType, Contractor, Employee, LeadStatus, OrderStatus, Product


class UiFlowSmokeTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="manager1", password="pass12345")
        self.employee = Employee.objects.create(user=self.user, role="Sales Manager", region="PL-N")
        self.contractor = Contractor.objects.create(
            name="Acme",
            tax_id="1111111111",
            owner=self.employee,
            region="PL-N",
        )
        self.client.force_login(self.user)
        LeadStatus.objects.get_or_create(code="new", defaults={"label": "Nowy"})
        OrderStatus.objects.get_or_create(code="draft", defaults={"label": "Robocze"})
        ActivityType.objects.get_or_create(code="meeting", defaults={"label": "Spotkanie"})
        self.product = Product.objects.create(sku="SKU-1", name="Produkt A", unit="pcs", is_active=True)

    def test_dashboard_renders(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Lejek sprzedazy")

    def test_new_modules_pages_render(self):
        pages = [
            reverse("contractor-list"),
            reverse("contact-list"),
            reverse("activity-list"),
            reverse("product-list"),
            reverse("pricelist-list"),
        ]
        for page in pages:
            response = self.client.get(page)
            self.assertEqual(response.status_code, 200)


class PriceListValidationTests(TestCase):
    def test_invalid_date_range_is_rejected(self):
        User = get_user_model()
        user = User.objects.create_user(username="user1", password="pass12345")
        employee = Employee.objects.create(user=user, role="Admin", region="PL-N")
        product = Product.objects.create(sku="SKU-2", name="Produkt B", unit="pcs", is_active=True)
        Contractor.objects.create(name="Contoso", tax_id="2222222222", owner=employee, region="PL-N")

        form = PriceListForm(
            data={
                "product": product.id,
                "valid_from": date(2026, 5, 10),
                "valid_to": date(2026, 5, 9),
                "price_net": "100.00",
            }
        )
        self.assertFalse(form.is_valid())
