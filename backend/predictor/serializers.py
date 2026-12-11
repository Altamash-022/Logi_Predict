
from datetime import timedelta
from rest_framework import serializers
from .models import Shipment, Carrier


class CarrierSerializer(serializers.ModelSerializer):

    class Meta:
        model = Carrier
        fields = "__all__"


class ShipmentSerializer(serializers.ModelSerializer):

    carrier_name = serializers.CharField(
        source="carrier.name",
        read_only=True
    )

    predicted_eta = serializers.SerializerMethodField()
    delivery_status = serializers.SerializerMethodField()

    def get_predicted_eta(self, obj):
        eta = obj.planned_eta + timedelta(
            hours=float(obj.predicted_delay_hours)
        )
        return serializers.DateTimeField().to_representation(eta)

    def get_delivery_status(self, obj):
        delay = obj.predicted_delay_hours

        if delay > 0.5:
            return "Delayed"
        elif delay < -0.5:
            return "Early"

        return "On Time"

    class Meta:
        model = Shipment
        fields = "__all__"


class PredictionSerializer(serializers.Serializer):

    origin = serializers.CharField(max_length=100)
    destination = serializers.CharField(max_length=100)
    carrier = serializers.CharField(max_length=100)
    weather_condition = serializers.CharField(max_length=50)

    distance_km = serializers.FloatField(
        min_value=0.1
    )

    planned_transit_hours = serializers.FloatField(
        min_value=0.1
    )

    warehouse_processing_hours = serializers.FloatField(
        min_value=0,
        default=1.5
    )
