from django.contrib import admin
from .models import Carrier, Shipment, BugReport


@admin.register(Carrier)
class CarrierAdmin(admin.ModelAdmin):
    list_display = ("name", "historical_delay_avg", "reliability_score")


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = (
        "shipment_id",
        "origin",
        "destination",
        "carrier",
        "weather_condition",
        "predicted_delay_hours",
        "risk_level",
        "status",
    )
    list_filter = ("risk_level", "status", "weather_condition", "carrier")
    search_fields = ("shipment_id", "origin", "destination")
@admin.register(BugReport)
class BugReportAdmin(admin.ModelAdmin):
    list_display = ("title", "severity", "status", "page_url", "created_at")
    list_filter = ("severity", "status", "created_at")
    search_fields = ("title", "description", "page_url", "reporter_email")
