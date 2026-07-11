from rest_framework import serializers
from .models import Driver


class DriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = [
            'id', 'name', 'phone_number', 'active',
            'max_stops_per_run', 'status',
        ]
        # status changes only via workflow actions, not direct edits
        read_only_fields = ['status']
