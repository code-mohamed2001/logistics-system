from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'status', 'priority',
                    'cash_amount', 'assigned_driver', 'created_date')
    list_filter = ('status', 'priority')
    search_fields = ('customer_name', 'address')
