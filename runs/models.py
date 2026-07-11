from django.db import models
from django.core.validators import MinValueValidator
from drivers.models import Driver
from orders.models import Order


class DeliveryRun(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        ASSIGNED = 'assigned', 'Assigned'
        EN_ROUTE = 'en_route', 'En Route'
        COMPLETED = 'completed', 'Completed'
        CASH_BANKED = 'cash_banked', 'Cash Banked'
        CANCELLED = 'cancelled', 'Cancelled'

    driver = models.ForeignKey(
        Driver,
        on_delete=models.PROTECT,
        related_name='delivery_runs',
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    total_cash_collected = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )
    started_date = models.DateTimeField(null=True, blank=True)
    completed_date = models.DateTimeField(null=True, blank=True)
    cash_banked_date = models.DateTimeField(null=True, blank=True)
    cash_banked_location = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Run #{self.pk} - {self.driver} ({self.status})"

    class Meta:
        ordering = ['-id']


class DeliveryStop(models.Model):
    class Status(models.TextChoices):
        ASSIGNED = 'assigned', 'Assigned'
        EN_ROUTE = 'en_route', 'En Route'
        DELIVERED = 'delivered', 'Delivered'
        FAILED = 'failed', 'Failed'

    delivery_run = models.ForeignKey(
        DeliveryRun,
        on_delete=models.CASCADE,
        related_name='stops',
    )
    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name='stops',
    )
    stop_sequence = models.PositiveIntegerField()
    customer_name = models.CharField(max_length=150)
    address = models.TextField()
    cash_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ASSIGNED,
    )
    delivered_date = models.DateTimeField(null=True, blank=True)
    failed_reason = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Stop #{self.stop_sequence} - Run #{self.delivery_run_id}"

    class Meta:
        ordering = ['delivery_run', 'stop_sequence']
        unique_together = ('delivery_run', 'stop_sequence')
