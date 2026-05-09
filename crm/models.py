from django.conf import settings
from django.db import models


class TimeAuditModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_updated",
    )

    class Meta:
        abstract = True


class Employee(TimeAuditModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=32)
    region = models.CharField(max_length=64)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.user.username} ({self.role})"


class LeadStatus(models.Model):
    code = models.CharField(max_length=32, unique=True)
    label = models.CharField(max_length=64)

    def __str__(self) -> str:
        return self.label


class OrderStatus(models.Model):
    code = models.CharField(max_length=32, unique=True)
    label = models.CharField(max_length=64)

    def __str__(self) -> str:
        return self.label


class ActivityType(models.Model):
    code = models.CharField(max_length=32, unique=True)
    label = models.CharField(max_length=64)

    def __str__(self) -> str:
        return self.label


class Contractor(TimeAuditModel):
    name = models.CharField(max_length=255)
    tax_id = models.CharField(max_length=20, unique=True)
    owner = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="contractors")
    region = models.CharField(max_length=64)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name


class ContactPerson(TimeAuditModel):
    contractor = models.ForeignKey(Contractor, on_delete=models.CASCADE, related_name="contacts")
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=50)
    position = models.CharField(max_length=128, blank=True, default="")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["contractor", "email"], name="uq_contact_email_per_contractor")
        ]

    def __str__(self) -> str:
        return self.full_name


class Lead(TimeAuditModel):
    contractor = models.ForeignKey(Contractor, on_delete=models.PROTECT, related_name="leads")
    contact_person = models.ForeignKey(ContactPerson, on_delete=models.SET_NULL, null=True, blank=True)
    owner = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="leads")
    status = models.ForeignKey(LeadStatus, on_delete=models.PROTECT)
    title = models.CharField(max_length=255)
    source = models.CharField(max_length=64, blank=True, default="")
    estimated_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    expected_close_date = models.DateField(null=True, blank=True)

    def __str__(self) -> str:
        return self.title


class SalesOpportunity(TimeAuditModel):
    lead = models.OneToOneField(Lead, on_delete=models.PROTECT, related_name="opportunity")
    owner = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="opportunities")
    stage = models.CharField(max_length=64)
    probability = models.PositiveSmallIntegerField(default=0)
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(probability__gte=0, probability__lte=100), name="ck_probability_0_100")
        ]


class Product(TimeAuditModel):
    sku = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=255)
    unit = models.CharField(max_length=32, default="pcs")
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name


class PriceList(TimeAuditModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="prices")
    valid_from = models.DateField()
    valid_to = models.DateField(null=True, blank=True)
    price_net = models.DecimalField(max_digits=12, decimal_places=2)


class Offer(TimeAuditModel):
    contractor = models.ForeignKey(Contractor, on_delete=models.PROTECT, related_name="offers")
    opportunity = models.ForeignKey(SalesOpportunity, on_delete=models.SET_NULL, null=True, blank=True)
    owner = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="offers")
    number = models.CharField(max_length=32, unique=True)
    revision = models.PositiveIntegerField(default=1)
    valid_until = models.DateField()


class OfferItem(TimeAuditModel):
    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price_net = models.DecimalField(max_digits=12, decimal_places=2)


class SalesOrder(TimeAuditModel):
    contractor = models.ForeignKey(Contractor, on_delete=models.PROTECT, related_name="orders")
    offer = models.ForeignKey(Offer, on_delete=models.SET_NULL, null=True, blank=True)
    owner = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="orders")
    status = models.ForeignKey(OrderStatus, on_delete=models.PROTECT)
    number = models.CharField(max_length=32, unique=True)
    ordered_at = models.DateField()


class SalesOrderItem(TimeAuditModel):
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price_net = models.DecimalField(max_digits=12, decimal_places=2)


class Payment(TimeAuditModel):
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField()
    paid_at = models.DateField(null=True, blank=True)


class Activity(TimeAuditModel):
    owner = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="activities")
    contractor = models.ForeignKey(Contractor, on_delete=models.PROTECT, related_name="activities")
    activity_type = models.ForeignKey(ActivityType, on_delete=models.PROTECT)
    happened_at = models.DateTimeField()
    notes = models.TextField(blank=True, default="")


class LeadStatusHistory(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="status_history")
    old_status = models.ForeignKey(LeadStatus, on_delete=models.PROTECT, related_name="old_status_rows")
    new_status = models.ForeignKey(LeadStatus, on_delete=models.PROTECT, related_name="new_status_rows")
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)


class OfferRevisionHistory(models.Model):
    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name="revision_history")
    old_revision = models.PositiveIntegerField()
    new_revision = models.PositiveIntegerField()
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)


class AuditLog(models.Model):
    table_name = models.CharField(max_length=64)
    operation = models.CharField(max_length=16)
    row_pk = models.CharField(max_length=128)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    payload = models.JSONField(default=dict, blank=True)
