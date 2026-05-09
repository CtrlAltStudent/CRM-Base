from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import (
    Contractor,
    Employee,
    Lead,
    LeadStatus,
    Offer,
    OrderStatus,
    Payment,
    SalesOpportunity,
    SalesOrder,
)
from .security import SecurityContext, can_access_contractor, mask_contact_value


class CrmModelTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="rep1", password="pass12345")
        self.employee = Employee.objects.create(user=self.user, role="Sales Rep", region="PL-N")
        self.lead_status, _ = LeadStatus.objects.get_or_create(code="new", defaults={"label": "Nowy"})
        self.order_status, _ = OrderStatus.objects.get_or_create(code="draft", defaults={"label": "Robocze"})
        self.contractor = Contractor.objects.create(
            name="Acme",
            tax_id="1234567890",
            owner=self.employee,
            region="PL-N",
        )

    def test_probability_constraint(self):
        lead = Lead.objects.create(
            contractor=self.contractor,
            owner=self.employee,
            status=self.lead_status,
            title="Lead 1",
            estimated_value=Decimal("1000.00"),
        )
        SalesOpportunity.objects.create(lead=lead, owner=self.employee, stage="new", probability=50, amount=Decimal("1000.00"))
        self.assertEqual(SalesOpportunity.objects.count(), 1)

    def test_order_payment_flow(self):
        offer = Offer.objects.create(
            contractor=self.contractor,
            owner=self.employee,
            number="OFF-1",
            revision=1,
            valid_until=date(2030, 1, 1),
        )
        order = SalesOrder.objects.create(
            contractor=self.contractor,
            owner=self.employee,
            offer=offer,
            status=self.order_status,
            number="SO-1",
            ordered_at=date.today(),
        )
        Payment.objects.create(sales_order=order, amount=Decimal("500.00"), due_date=date.today())
        self.assertEqual(order.payments.count(), 1)


class SecurityTests(TestCase):
    def test_can_access_by_owner(self):
        ctx = SecurityContext(role="Sales Rep", region="PL-N", employee_id=10)
        self.assertTrue(can_access_contractor(ctx, owner_employee_id=10, contractor_region="PL-S"))
        self.assertFalse(can_access_contractor(ctx, owner_employee_id=11, contractor_region="PL-N"))

    def test_mask_contact_value(self):
        self.assertEqual(mask_contact_value("jan.nowak@example.com", "Sales Rep"), "ja***@example.com")
        self.assertEqual(mask_contact_value("601602603", "Back Office"), "60***03")
        self.assertEqual(mask_contact_value("jan.nowak@example.com", "Admin"), "jan.nowak@example.com")
