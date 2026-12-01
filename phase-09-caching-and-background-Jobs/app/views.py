from django.db.models import Count, Sum  # noqa: I001
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order
from django.core.cache import cache

import logging
import time

cached_key = "product-sales:completed:v1"
CACHE_TIMEOUT = 300

logger = logging.getLogger(__name__)


class ProductSalesReportView(APIView):
    def get(self, request):
        start = time.perf_counter()
        cached_report = cache.get(cached_key)
        
        if cached_report is not None:
            elapsed_time = (time.perf_counter() - start) * 1000  # Convert to milliseconds
            logger.info(f"Cache hit: Returning cached product sales report. Time taken: {elapsed_time:.4f} milliseconds.")
            return Response(cached_report, status=status.HTTP_200_OK)
           

        report = list(
            Order.objects.filter(status=Order.StatusChoices.COMPLETED)
            .values("product__id", "product__name")
            .annotate(number_of_orders=Count("id"), units_sold=Sum("quantity"))
        )

        cache.set(cached_key, report, timeout=CACHE_TIMEOUT)
        elapsed_time = time.perf_counter() - start
        logger.info(f"Cache miss: Product sales report generated and cached. Time taken: {elapsed_time:.4f} milliseconds.")
         
    
        return Response(report, status=status.HTTP_200_OK)
