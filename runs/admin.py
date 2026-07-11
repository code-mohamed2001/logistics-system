from django.contrib import admin
from .models import DeliveryRun, DeliveryStop


class DeliveryStopInline(admin.TabularInline):
    model = DeliveryStop
    extra = 0
    readonly_fields = ('order', 'stop_sequence',
                       'customer_name', 'address', 'cash_amount')


@admin.register(DeliveryRun)
class DeliveryRunAdmin(admin.ModelAdmin):
    list_display = ('id', 'driver', 'status',
                    'total_cash_collected', 'started_date', 'completed_date')
    list_filter = ('status',)
    inlines = [DeliveryStopInline]


@admin.register(DeliveryStop)
class DeliveryStopAdmin(admin.ModelAdmin):
    list_display = ('id', 'delivery_run', 'stop_sequence',
                    'customer_name', 'status')
    list_filter = ('status',)
