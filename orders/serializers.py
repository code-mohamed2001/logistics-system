from rest_framework import serializers
from .models import Order


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            'id', 'customer_name', 'customer_phone', 'address',
            'cash_amount', 'priority', 'status',
            'assigned_driver', 'delivery_run',
            'created_date', 'delivered_date',
        ]
        read_only_fields = [
            'status', 'assigned_driver', 'delivery_run', 'delivered_date',
        ]
