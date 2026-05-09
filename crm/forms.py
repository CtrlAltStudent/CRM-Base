from django import forms
from .models import (
    Activity,
    ContactPerson,
    Contractor,
    Lead,
    Offer,
    Payment,
    PriceList,
    Product,
    SalesOrder,
)


class BaseModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, (forms.TextInput, forms.NumberInput, forms.DateInput, forms.DateTimeInput, forms.EmailInput)):
                widget.attrs.update({"class": "input"})
            elif isinstance(widget, forms.Select):
                widget.attrs.update({"class": "select"})
            elif isinstance(widget, forms.Textarea):
                widget.attrs.update({"class": "textarea"})


class LeadForm(BaseModelForm):
    class Meta:
        model = Lead
        fields = [
            "contractor",
            "contact_person",
            "owner",
            "status",
            "title",
            "source",
            "estimated_value",
            "expected_close_date",
        ]


class OfferForm(BaseModelForm):
    class Meta:
        model = Offer
        fields = ["contractor", "opportunity", "owner", "number", "revision", "valid_until"]


class SalesOrderForm(BaseModelForm):
    class Meta:
        model = SalesOrder
        fields = ["contractor", "offer", "owner", "status", "number", "ordered_at"]


class PaymentForm(BaseModelForm):
    class Meta:
        model = Payment
        fields = ["sales_order", "amount", "due_date", "paid_at"]


class ContractorForm(BaseModelForm):
    class Meta:
        model = Contractor
        fields = ["name", "tax_id", "owner", "region", "is_active"]


class ContactPersonForm(BaseModelForm):
    class Meta:
        model = ContactPerson
        fields = ["contractor", "full_name", "email", "phone", "position"]


class ActivityForm(BaseModelForm):
    class Meta:
        model = Activity
        fields = ["owner", "contractor", "activity_type", "happened_at", "notes"]


class ProductForm(BaseModelForm):
    class Meta:
        model = Product
        fields = ["sku", "name", "unit", "is_active"]


class PriceListForm(BaseModelForm):
    class Meta:
        model = PriceList
        fields = ["product", "valid_from", "valid_to", "price_net"]

    def clean(self):
        cleaned = super().clean()
        valid_from = cleaned.get("valid_from")
        valid_to = cleaned.get("valid_to")
        if valid_to and valid_from and valid_to < valid_from:
            raise forms.ValidationError("Data valid_to nie moze byc wczesniejsza niz valid_from.")
        return cleaned
