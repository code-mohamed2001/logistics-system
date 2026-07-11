# Create your models here.
from django.db import models
from django.core.validators import MinValueValidator


class Driver(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        ON_RUN = 'on_run', 'On Run'
        INACTIVE = 'inactive', 'Inactive'

    name = models.CharField(max_length=150, blank=True)
    # required by default (blank=False)
    phone_number = models.CharField(max_length=20)
    active = models.BooleanField(default=True)
    max_stops_per_run = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )

    def __str__(self):
        return self.name or f"Driver #{self.pk}"

    class Meta:
        ordering = ['name']
