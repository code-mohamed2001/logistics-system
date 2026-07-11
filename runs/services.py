from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from drivers.models import Driver
from orders.models import Order
from .models import DeliveryRun, DeliveryStop


@transaction.atomic
def build_run(driver_id):
    """Assign open orders to a driver as a new Draft run."""
    try:
        driver = Driver.objects.select_for_update().get(pk=driver_id)
    except Driver.DoesNotExist:
        raise ValidationError({"driver_id": "Driver not found."})

    if not driver.active:
        raise ValidationError(
            {"driver": "Inactive drivers cannot be assigned to new runs."})

    if driver.status == Driver.Status.ON_RUN:
        raise ValidationError(
            {"driver": "This driver is already on an active run."})

    open_orders = list(
        Order.objects.select_for_update()
        .filter(status=Order.Status.OPEN)
        .order_by('created_date')[:driver.max_stops_per_run]
    )

    if not open_orders:
        raise ValidationError(
            {"orders": "No open orders available to build a run."})

    run = DeliveryRun.objects.create(
        driver=driver, status=DeliveryRun.Status.DRAFT)

    for sequence, order in enumerate(open_orders, start=1):
        DeliveryStop.objects.create(
            delivery_run=run,
            order=order,
            stop_sequence=sequence,
            customer_name=order.customer_name,
            address=order.address,
            cash_amount=order.cash_amount,
            status=DeliveryStop.Status.ASSIGNED,
        )
        order.status = Order.Status.ASSIGNED
        order.assigned_driver = driver
        order.delivery_run = run
        order.save(update_fields=['status', 'assigned_driver', 'delivery_run'])

    run.status = DeliveryRun.Status.ASSIGNED
    run.save(update_fields=['status'])

    return run


@transaction.atomic
def start_run(run):
    """Dispatch the driver: run, orders, and stops all move to En Route."""
    if run.status not in (DeliveryRun.Status.DRAFT, DeliveryRun.Status.ASSIGNED):
        raise ValidationError(
            {"run": f"Cannot start a run with status '{run.status}'."})

    run.status = DeliveryRun.Status.EN_ROUTE
    run.started_date = timezone.now()
    run.save(update_fields=['status', 'started_date'])

    run.stops.update(status=DeliveryStop.Status.EN_ROUTE)
    Order.objects.filter(delivery_run=run).update(status=Order.Status.EN_ROUTE)

    driver = run.driver
    driver.status = Driver.Status.ON_RUN
    driver.save(update_fields=['status'])

    return run


@transaction.atomic
def mark_stop_delivered(stop):
    if stop.status != DeliveryStop.Status.EN_ROUTE:
        raise ValidationError(
            {"stop": f"Cannot mark stop delivered from status '{stop.status}'."})

    now = timezone.now()

    stop.status = DeliveryStop.Status.DELIVERED
    stop.delivered_date = now
    stop.save(update_fields=['status', 'delivered_date'])

    order = stop.order
    order.status = Order.Status.DELIVERED
    order.delivered_date = now
    order.save(update_fields=['status', 'delivered_date'])

    run = stop.delivery_run
    run.total_cash_collected += stop.cash_amount
    run.save(update_fields=['total_cash_collected'])

    return stop


@transaction.atomic
def mark_stop_failed(stop, failed_reason):
    if not failed_reason:
        raise ValidationError(
            {"failed_reason": "A reason is required to mark a stop as failed."})

    if stop.status != DeliveryStop.Status.EN_ROUTE:
        raise ValidationError(
            {"stop": f"Cannot mark stop failed from status '{stop.status}'."})

    stop.status = DeliveryStop.Status.FAILED
    stop.failed_reason = failed_reason
    stop.save(update_fields=['status', 'failed_reason'])

    order = stop.order
    order.status = Order.Status.FAILED
    order.save(update_fields=['status'])

    return stop


@transaction.atomic
def complete_run(run):
    unresolved = run.stops.exclude(
        status__in=[DeliveryStop.Status.DELIVERED, DeliveryStop.Status.FAILED]
    )
    if unresolved.exists():
        raise ValidationError(
            {"run": "All stops must be Delivered or Failed before completing the run."})

    run.status = DeliveryRun.Status.COMPLETED
    run.completed_date = timezone.now()
    run.save(update_fields=['status', 'completed_date'])

    driver = run.driver
    driver.status = Driver.Status.AVAILABLE
    driver.save(update_fields=['status'])

    return run


@transaction.atomic
def bank_cash(run, cash_banked_location):
    if run.status != DeliveryRun.Status.COMPLETED:
        raise ValidationError(
            {"run": f"Cannot bank cash for a run with status '{run.status}'."})

    run.status = DeliveryRun.Status.CASH_BANKED
    run.cash_banked_date = timezone.now()
    run.cash_banked_location = cash_banked_location
    run.save(update_fields=[
             'status', 'cash_banked_date', 'cash_banked_location'])

    Order.objects.filter(
        delivery_run=run, status=Order.Status.DELIVERED
    ).update(status=Order.Status.CASH_BANKED)

    return run
