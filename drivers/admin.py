from django.contrib import admin
from .models import Driver


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone_number', 'active',
                    'status', 'max_stops_per_run')
    list_filter = ('active', 'status')
    search_fields = ('name', 'phone_number')
