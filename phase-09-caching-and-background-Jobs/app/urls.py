from django.urls import path

from .views import ProductSalesReportView

urlpatterns = [
    path("product-sales/", ProductSalesReportView.as_view(), name="product-sales"),
]
