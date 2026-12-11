
import uuid
from datetime import timedelta

from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Shipment, Carrier
from .serializers import (
    ShipmentSerializer,
    CarrierSerializer,
    PredictionSerializer
)
from .services.ml_predictor import DelayPredictorService


@api_view(["GET"])
def health_check(request):
    return Response({
        "status": "running",
        "project": "Supply Chain Delivery Predictor"
    })


@api_view(["GET"])
def shipment_list(request):
    shipments = Shipment.objects.all()
    serializer = ShipmentSerializer(shipments, many=True)
    return Response(serializer.data)


@api_view(["GET"])
def carrier_list(request):
    carriers = Carrier.objects.all()
    serializer = CarrierSerializer(carriers, many=True)
    return Response(serializer.data)


@api_view(["POST"])
def predict_shipment(request):

    serializer = PredictionSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    carrier = Carrier.objects.filter(
        name=data["carrier"]
    ).first()

    if carrier is None:
        return Response({
            "error": "Carrier not found"
        }, status=status.HTTP_400_BAD_REQUEST)

    created_at = timezone.now()

    planned_eta = created_at + timedelta(
        hours=data["planned_transit_hours"]
    )

    delay = float(DelayPredictorService.predict_delay(
        origin=data["origin"],
        destination=data["destination"],
        carrier=carrier.name,
        weather_condition=data["weather_condition"],
        distance_km=data["distance_km"],
        warehouse_processing_hours=data[
            "warehouse_processing_hours"
        ],
        historical_carrier_delay_avg=(
            carrier.historical_delay_avg
        ),
        shipment_created_at=created_at.isoformat(),
        planned_eta=planned_eta.isoformat()
    ))

    shipment = Shipment.objects.create(
        shipment_id="SHP-" + uuid.uuid4().hex[:20],
        shipment_created_at=created_at,
        origin=data["origin"],
        destination=data["destination"],
        carrier=carrier,
        distance_km=data["distance_km"],
        weather_condition=data["weather_condition"],
        planned_eta=planned_eta,
        warehouse_processing_hours=data[
            "warehouse_processing_hours"
        ],
        historical_carrier_delay_avg=(
            carrier.historical_delay_avg
        ),
        predicted_delay_hours=round(delay, 2),
        status="IN_TRANSIT"
    )

    return Response(
        ShipmentSerializer(shipment).data,
        status=status.HTTP_201_CREATED
    )


def _is_valid_range(val, low, high):
    try:
        num = float(val)
    except (TypeError, ValueError):
        return False
    return low <= num <= high