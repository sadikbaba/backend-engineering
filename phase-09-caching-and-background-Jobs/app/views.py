import logging
import time

from django.core.cache import cache
from django.db import transaction
from django.db.models import Count, Sum
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order
from .serializers import OrderSerializer
from .tasks import send_order_confirmation

cached_key = "product-sales:completed:v1"
CACHE_TIMEOUT = 300

logger = logging.getLogger(__name__)


def elapsed_ms(start):
    return (time.perf_counter() - start) * 1000


class ProductSalesReportView(APIView):
    def get(self, request):
        start = time.perf_counter()
        cached_report = cache.get(cached_key)

        if cached_report is not None:
            logger.info("Cache hit: %.4f ms", elapsed_ms(start))
            return Response(cached_report, status=status.HTTP_200_OK)

        report = list(
            Order.objects.filter(status=Order.StatusChoices.COMPLETED)
            .values("product__id", "product__name")
            .annotate(number_of_orders=Count("id"), units_sold=Sum("quantity"))
        )

        cache.set(cached_key, report, timeout=CACHE_TIMEOUT)
        logger.info("Cache miss: %.4f ms", elapsed_ms(start))
        return Response(report, status=status.HTTP_200_OK)


class OrderCreateView(APIView):
    def post(self, request):
        serializer = OrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            order = serializer.save()

            transaction.on_commit(lambda: cache.delete(cached_key))
            transaction.on_commit(lambda: send_order_confirmation.delay(order.id))

        logger.info("Order created, cache invalidation and email scheduled")
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
