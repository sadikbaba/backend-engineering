from django.db import models

# Create your models here.


class WebhookEvent(models.Model):
    payment_id = models.CharField(max_length=64)
    event_type = models.CharField(max_length=32)
    amount = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["payment_id", "event_type"],
                name="unique_webhook_event_identity",
            )
        ]
