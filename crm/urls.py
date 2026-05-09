from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("contractors/", views.ContractorListView.as_view(), name="contractor-list"),
    path("contractors/new/", views.ContractorCreateView.as_view(), name="contractor-create"),
    path("contractors/<int:pk>/edit/", views.ContractorUpdateView.as_view(), name="contractor-edit"),
    path("contacts/", views.ContactPersonListView.as_view(), name="contact-list"),
    path("contacts/new/", views.ContactPersonCreateView.as_view(), name="contact-create"),
    path("contacts/<int:pk>/edit/", views.ContactPersonUpdateView.as_view(), name="contact-edit"),
    path("activities/", views.ActivityListView.as_view(), name="activity-list"),
    path("activities/new/", views.ActivityCreateView.as_view(), name="activity-create"),
    path("products/", views.ProductListView.as_view(), name="product-list"),
    path("products/new/", views.ProductCreateView.as_view(), name="product-create"),
    path("prices/", views.PriceListListView.as_view(), name="pricelist-list"),
    path("prices/new/", views.PriceListCreateView.as_view(), name="pricelist-create"),
    path("leads/", views.LeadListView.as_view(), name="lead-list"),
    path("leads/new/", views.LeadCreateView.as_view(), name="lead-create"),
    path("leads/<int:lead_id>/convert/", views.run_convert_lead, name="lead-convert"),
    path("offers/", views.OfferListView.as_view(), name="offer-list"),
    path("offers/new/", views.OfferCreateView.as_view(), name="offer-create"),
    path("offers/<int:offer_id>/create-order/", views.run_create_order, name="offer-create-order"),
    path("orders/", views.SalesOrderListView.as_view(), name="order-list"),
    path("orders/new/", views.SalesOrderCreateView.as_view(), name="order-create"),
    path("payments/", views.PaymentListView.as_view(), name="payment-list"),
    path("payments/new/", views.PaymentCreateView.as_view(), name="payment-create"),
]
