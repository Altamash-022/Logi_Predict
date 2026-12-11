
from django.db import models
from datetime import timedelta


class Carrier(models.Model):
    name = models.CharField(max_length=100, unique=True)
    historical_delay_avg = models.FloatField(default=0.0)
    reliability_score = models.FloatField(default=95.0)

    def __str__(self):
        return f"{self.name} (Avg Delay: {self.historical_delay_avg:.1f}h)"


class Shipment(models.Model):
    RISK_CHOICES = [
        ("ON_TIME", "On Time"),
        ("WATCH", "Watch"),
        ("AT_RISK", "At Risk"),
    ]

    STATUS_CHOICES = [
        ("IN_TRANSIT", "In Transit"),
        ("REROUTED", "Rerouted"),
        ("DELIVERED", "Delivered"),
    ]

    shipment_id = models.CharField(max_length=30, unique=True)
    shipment_created_at = models.DateTimeField()
    origin = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)

    carrier = models.ForeignKey(
        Carrier,
        on_delete=models.CASCADE,
        related_name="shipments"
    )

    distance_km = models.FloatField()
    weather_condition = models.CharField(max_length=50)
    planned_eta = models.DateTimeField()
    warehouse_processing_hours = models.FloatField()
    historical_carrier_delay_avg = models.FloatField()

    # ML Prediction & Dispatcher Flags
    predicted_delay_hours = models.FloatField(default=0.0)
    actual_delay_hours = models.FloatField(null=True, blank=True)

    risk_level = models.CharField(
        max_length=15,
        choices=RISK_CHOICES,
        default="ON_TIME"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="IN_TRANSIT"
    )

    reroute_notes = models.TextField(blank=True, default="")
    created_record_at = models.DateTimeField(auto_now_add=True)

    # Calculate Predicted ETA
    @property
    def predicted_eta(self):
        return self.planned_eta + timedelta(
            hours=float(self.predicted_delay_hours)
        )

    # Calculate Delivery Status
    @property
    def delivery_status(self):
        if self.predicted_delay_hours > 0.5:
            return "Delayed"
        elif self.predicted_delay_hours < -0.5:
            return "Early"
        return "On Time"

    class Meta:
        ordering = [
            "-predicted_delay_hours",
            "-shipment_created_at"
        ]

    def save(self, *args, **kwargs):
        if self.predicted_delay_hours >= 4.0:
            self.risk_level = "AT_RISK"
        elif self.predicted_delay_hours >= 2.0:
            self.risk_level = "WATCH"
        else:
            self.risk_level = "ON_TIME"

        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.shipment_id}: "
            f"{self.origin} -> {self.destination} "
            f"({self.risk_level})"
        )

class BugReport(models.Model):
    SEVERITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("CRITICAL", "Critical"),
    ]

    STATUS_CHOICES = [
        ("OPEN", "Open"),
        ("IN_PROGRESS", "In Progress"),
        ("RESOLVED", "Resolved"),
    ]

    title = models.CharField(max_length=160)
    page_url = models.CharField(max_length=255, blank=True, default="")
    severity = models.CharField(max_length=15, choices=SEVERITY_CHOICES, default="MEDIUM")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="OPEN")
    description = models.TextField()
    steps_to_reproduce = models.TextField(blank=True, default="")
    reporter_email = models.EmailField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.severity}] {self.title} ({self.status})"
