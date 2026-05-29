from datetime import timedelta

from django.contrib import messages
from django.db import connection
from django.db.utils import OperationalError
from django.utils import timezone
from django.shortcuts import redirect, render
from django.views.generic import CreateView, ListView, UpdateView
from django.db.models import Count, Sum

from .forms import (
    ActivityForm,
    ContactPersonForm,
    ContractorForm,
    LeadForm,
    OfferForm,
    PaymentForm,
    PriceListForm,
    ProductForm,
    SalesOrderForm,
)
from .models import (
    Activity,
    ContactPerson,
    Contractor,
    Employee,
    Lead,
    LeadStatus,
    Offer,
    Payment,
    PriceList,
    Product,
    SalesOrder,
    SalesOpportunity,
)
from .services import convert_lead_to_opportunity, create_sales_order_from_offer


def _user_role(request):
    if not request.user.is_authenticated:
        return "Guest"
    first_group = request.user.groups.order_by("name").values_list("name", flat=True).first()
    if first_group:
        return first_group
    try:
        return request.user.employee.role
    except Employee.DoesNotExist:
        return "Admin"


def _can_edit_data(request):
    return _user_role(request) in {"Admin", "Sales Manager", "Back Office", "Finance"}


class LeadCreateView(CreateView):
    model = Lead
    form_class = LeadForm
    template_name = "crm/form.html"
    success_url = "/leads/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nowy lead"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class LeadListView(ListView):
    model = Lead
    template_name = "crm/lead_list.html"

    def get_queryset(self):
        queryset = Lead.objects.select_related("contractor", "owner__user", "status")
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(title__icontains=search)
        return queryset.order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search"] = self.request.GET.get("q", "").strip()
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class OfferCreateView(CreateView):
    model = Offer
    form_class = OfferForm
    template_name = "crm/form.html"
    success_url = "/offers/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nowa oferta"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class OfferListView(ListView):
    model = Offer
    template_name = "crm/offer_list.html"

    def get_queryset(self):
        queryset = Offer.objects.select_related("contractor", "owner__user")
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(number__icontains=search)
        return queryset.order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search"] = self.request.GET.get("q", "").strip()
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class SalesOrderCreateView(CreateView):
    model = SalesOrder
    form_class = SalesOrderForm
    template_name = "crm/form.html"
    success_url = "/orders/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nowe zamowienie"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class SalesOrderListView(ListView):
    model = SalesOrder
    template_name = "crm/order_list.html"

    def get_queryset(self):
        queryset = SalesOrder.objects.select_related("contractor", "status", "owner__user")
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(number__icontains=search)
        return queryset.order_by("-ordered_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search"] = self.request.GET.get("q", "").strip()
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class PaymentCreateView(CreateView):
    model = Payment
    form_class = PaymentForm
    template_name = "crm/form.html"
    success_url = "/payments/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nowa platnosc"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class PaymentListView(ListView):
    model = Payment
    template_name = "crm/payment_list.html"

    def get_queryset(self):
        queryset = Payment.objects.select_related("sales_order")
        status_filter = self.request.GET.get("status", "").strip()
        if status_filter == "overdue":
            queryset = queryset.filter(paid_at__isnull=True, due_date__lt=timezone.now().date())
        return queryset.order_by("due_date")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_filter"] = self.request.GET.get("status", "").strip()
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ContractorListView(ListView):
    model = Contractor
    template_name = "crm/contractor_list.html"

    def get_queryset(self):
        queryset = Contractor.objects.select_related("owner__user")
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(name__icontains=search)
        return queryset.order_by("name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search"] = self.request.GET.get("q", "").strip()
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ContractorCreateView(CreateView):
    model = Contractor
    form_class = ContractorForm
    template_name = "crm/form.html"
    success_url = "/contractors/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nowy kontrahent"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ContractorUpdateView(UpdateView):
    model = Contractor
    form_class = ContractorForm
    template_name = "crm/form.html"
    success_url = "/contractors/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Edytuj kontrahenta"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ContactPersonListView(ListView):
    model = ContactPerson
    template_name = "crm/contact_list.html"

    def get_queryset(self):
        queryset = ContactPerson.objects.select_related("contractor")
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(full_name__icontains=search)
        return queryset.order_by("full_name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search"] = self.request.GET.get("q", "").strip()
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ContactPersonCreateView(CreateView):
    model = ContactPerson
    form_class = ContactPersonForm
    template_name = "crm/form.html"
    success_url = "/contacts/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nowa osoba kontaktowa"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ContactPersonUpdateView(UpdateView):
    model = ContactPerson
    form_class = ContactPersonForm
    template_name = "crm/form.html"
    success_url = "/contacts/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Edytuj osobe kontaktowa"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ActivityListView(ListView):
    model = Activity
    template_name = "crm/activity_list.html"

    def get_queryset(self):
        queryset = Activity.objects.select_related("owner__user", "contractor", "activity_type")
        owner_id = self.request.GET.get("owner")
        contractor_id = self.request.GET.get("contractor")
        date_from = self.request.GET.get("from")
        date_to = self.request.GET.get("to")
        if owner_id:
            queryset = queryset.filter(owner_id=owner_id)
        if contractor_id:
            queryset = queryset.filter(contractor_id=contractor_id)
        if date_from:
            queryset = queryset.filter(happened_at__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(happened_at__date__lte=date_to)
        return queryset.order_by("-happened_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["owners"] = Employee.objects.select_related("user").order_by("user__username")
        context["contractors"] = Contractor.objects.order_by("name")
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ActivityCreateView(CreateView):
    model = Activity
    form_class = ActivityForm
    template_name = "crm/form.html"
    success_url = "/activities/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nowa aktywnosc"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ProductListView(ListView):
    model = Product
    template_name = "crm/product_list.html"

    def get_queryset(self):
        queryset = Product.objects.all()
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(name__icontains=search)
        return queryset.order_by("name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        for product in context["object_list"]:
            price = (
                PriceList.objects.filter(product=product, valid_from__lte=today)
                .filter(valid_to__isnull=True)
                .order_by("-valid_from")
                .first()
            )
            if not price:
                price = (
                    PriceList.objects.filter(product=product, valid_from__lte=today, valid_to__gte=today)
                    .order_by("-valid_from")
                    .first()
                )
            product.current_price = price
        context["search"] = self.request.GET.get("q", "").strip()
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = "crm/form.html"
    success_url = "/products/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nowy produkt"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class PriceListListView(ListView):
    model = PriceList
    template_name = "crm/pricelist_list.html"

    def get_queryset(self):
        queryset = PriceList.objects.select_related("product")
        product_id = self.request.GET.get("product")
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        return queryset.order_by("-valid_from")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["products"] = Product.objects.order_by("name")
        context["selected_product"] = self.request.GET.get("product", "").strip()
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


class PriceListCreateView(CreateView):
    model = PriceList
    form_class = PriceListForm
    template_name = "crm/form.html"
    success_url = "/prices/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nowa pozycja cennika"
        context["can_edit_data"] = _can_edit_data(self.request)
        return context


def dashboard(request):
    kpi = {
        "contractors": Contractor.objects.count(),
        "leads": Lead.objects.count(),
        "offers": Offer.objects.count(),
        "orders": SalesOrder.objects.count(),
        "opportunities": SalesOpportunity.objects.count(),
        "activities_month": Activity.objects.filter(happened_at__gte=timezone.now() - timedelta(days=30)).count(),
    }

    activity_stats = list(
        Activity.objects.select_related("owner__user")
        .values("owner__user__username")
        .annotate(total=Count("id"))
        .order_by("-total")[:8]
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM vw_sales_funnel;")
            sales_funnel = cursor.fetchall()
            cursor.execute("SELECT * FROM vw_overdue_payments;")
            overdue = cursor.fetchall()
    except OperationalError:
        # SQLite fallback: reproduce dashboard data via ORM when SQL views are unavailable.
        sales_funnel = list(
            LeadStatus.objects.annotate(
                lead_count=Count("lead"),
                estimated_sum=Sum("lead__estimated_value"),
            )
            .values_list("code", "label", "lead_count", "estimated_sum")
            .order_by("code")
        )
        overdue = list(
            Payment.objects.filter(paid_at__isnull=True, due_date__lt=timezone.now().date())
            .select_related("sales_order__contractor")
            .values_list(
                "id",
                "sales_order__number",
                "sales_order__contractor__name",
                "amount",
                "due_date",
            )
        )
    return render(
        request,
        "crm/dashboard.html",
        {
            "sales_funnel": sales_funnel,
            "overdue": overdue,
            "kpi": kpi,
            "activity_stats": activity_stats,
            "can_edit_data": _can_edit_data(request),
        },
    )


def run_convert_lead(request, lead_id: int):
    employee_id = int(request.GET.get("employee_id", "1"))
    try:
        convert_lead_to_opportunity(lead_id, employee_id)
        messages.success(request, "Lead converted to opportunity.")
    except OperationalError:
        messages.warning(
            request,
            "Konwersja przez procedure SQL jest dostepna tylko na PostgreSQL.",
        )
    return redirect("/leads/")


def run_create_order(request, offer_id: int):
    try:
        create_sales_order_from_offer(offer_id)
        messages.success(request, "Sales order created from offer.")
    except OperationalError:
        messages.warning(
            request,
            "Tworzenie zamowienia przez procedure SQL jest dostepne tylko na PostgreSQL.",
        )
    return redirect("/orders/")
