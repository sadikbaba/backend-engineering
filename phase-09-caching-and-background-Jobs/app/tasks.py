from celery import shared_task

from .models import Order
from django.core.mail import send_mail


@shared_task(
    auto_retry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 5}
)
def send_order_confirmation(order_id):
    try:
        order = Order.objects.select_related("product").get(id=order_id)
        send_mail(
            subject="Order Confirmation",
            message=f"Your order for {order.product.name} has been received.",
            from_email=None,
            recipient_list=[order.customer_email],
        )
    except Order.DoesNotExist:
        # Handle the case where the order does not exist
        pass
