from rest_framework import serializers

from .models import Order, Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "price", "created_at"]  # noqa: RUF012


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ["id", "product", "customer_email", "status", "quantity", "created_at"]  # noqa: RUF012
        read_only_fields = ["id", "status", "created_at"]
