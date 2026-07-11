from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from core.permissions import IsManager, IsManagerOrDispatcher, IsOwnDriverStop
from .models import DeliveryRun, DeliveryStop
from .serializers import (
    DeliveryRunSerializer, DeliveryStopSerializer, BuildRunSerializer,
    MarkStopFailedSerializer, BankCashSerializer,
)
from . import services


class DeliveryRunViewSet(viewsets.ModelViewSet):
    queryset = DeliveryRun.objects.all().prefetch_related('stops')
    serializer_class = DeliveryRunSerializer
    filterset_fields = ['status']
    http_method_names = ['get', 'head', 'post']

    def get_permissions(self):
        if self.action in ['build', 'start']:
            return [IsManagerOrDispatcher()]
        if self.action in ['complete', 'bank_cash']:
            return [IsManager()]
        if self.action in ['deliver_stop', 'fail_stop']:
            return [IsOwnDriverStop()]
        return [IsManagerOrDispatcher()]

    @action(detail=False, methods=['post'])
    def build(self, request):
        input_serializer = BuildRunSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        run = services.build_run(
            driver_id=input_serializer.validated_data['driver_id'])
        return Response(DeliveryRunSerializer(run).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        run = self.get_object()
        run = services.start_run(run)
        return Response(DeliveryRunSerializer(run).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        run = self.get_object()
        run = services.complete_run(run)
        return Response(DeliveryRunSerializer(run).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='bank-cash')
    def bank_cash(self, request, pk=None):
        run = self.get_object()
        input_serializer = BankCashSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        run = services.bank_cash(
            run, input_serializer.validated_data['cash_banked_location'])
        return Response(DeliveryRunSerializer(run).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='stops/(?P<stop_id>[^/.]+)/deliver')
    def deliver_stop(self, request, pk=None, stop_id=None):
        run = self.get_object()
        try:
            stop = run.stops.get(pk=stop_id)
        except DeliveryStop.DoesNotExist:
            raise ValidationError({"stop": "Stop not found on this run."})

        stop = services.mark_stop_delivered(stop)
        return Response(DeliveryStopSerializer(stop).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='stops/(?P<stop_id>[^/.]+)/fail')
    def fail_stop(self, request, pk=None, stop_id=None):
        run = self.get_object()
        try:
            stop = run.stops.get(pk=stop_id)
        except DeliveryStop.DoesNotExist:
            raise ValidationError({"stop": "Stop not found on this run."})

        input_serializer = MarkStopFailedSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        stop = services.mark_stop_failed(
            stop, input_serializer.validated_data['failed_reason'])
        return Response(DeliveryStopSerializer(stop).data, status=status.HTTP_200_OK)
