from rest_framework import serializers
from .models import DeliveryRun, DeliveryStop


class DeliveryStopSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryStop
        fields = [
            'id', 'order', 'stop_sequence', 'customer_name', 'address',
            'cash_amount', 'status', 'delivered_date', 'failed_reason',
        ]
        read_only_fields = fields  # stops are only ever changed via workflow actions


class DeliveryRunSerializer(serializers.ModelSerializer):
    stops = DeliveryStopSerializer(many=True, read_only=True)
    driver_name = serializers.CharField(source='driver.name', read_only=True)

    class Meta:
        model = DeliveryRun
        fields = [
            'id', 'driver', 'driver_name', 'status', 'total_cash_collected',
            'started_date', 'completed_date',
            'cash_banked_date', 'cash_banked_location',
            'stops',
        ]
        read_only_fields = [
            'status', 'total_cash_collected', 'started_date', 'completed_date',
            'cash_banked_date', 'cash_banked_location',
        ]


class BuildRunSerializer(serializers.Serializer):
    driver_id = serializers.IntegerField()


class MarkStopFailedSerializer(serializers.Serializer):
    failed_reason = serializers.CharField(max_length=255, allow_blank=False)


class BankCashSerializer(serializers.Serializer):
    cash_banked_location = serializers.CharField(
        max_length=255, allow_blank=False)
