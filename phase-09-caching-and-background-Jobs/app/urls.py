from django.urls import path

from .views import OrderCreateView, ProductSalesReportView

urlpatterns = [
    path("product-sales/", ProductSalesReportView.as_view(), name="product-sales"),
    path("orders/", OrderCreateView.as_view(), name="order-create"),
]
