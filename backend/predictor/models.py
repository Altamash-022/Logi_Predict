
from django.db import models
from datetime import timedelta


class Carrier(models.Model):
    name = models.CharField(max_length=100, unique=True)
    historical_delay_avg = models.FloatField(default=0.0)
    reliability_score = models.FloatField(default=95.0)

    def __str__(self):
        return f"{self.name} (Avg Delay: {self.historical_delay_avg:.1f}h)"



HUB_DISTANCES_KM = {
    ("Ahmedabad", "Bengaluru"): 1490.0,
    ("Ahmedabad", "Chennai"): 1810.0,
    ("Ahmedabad", "Delhi"): 940.0,
    ("Ahmedabad", "Hyderabad"): 1220.0,
    ("Ahmedabad", "Kolkata"): 2060.0,
    ("Ahmedabad", "Mumbai"): 525.0,
    ("Bengaluru", "Chennai"): 350.0,
    ("Bengaluru", "Delhi"): 2150.0,
    ("Bengaluru", "Hyderabad"): 570.0,
    ("Bengaluru", "Kolkata"): 1870.0,
    ("Bengaluru", "Mumbai"): 985.0,
    ("Chennai", "Delhi"): 2190.0,
    ("Chennai", "Hyderabad"): 625.0,
    ("Chennai", "Kolkata"): 1680.0,
    ("Chennai", "Mumbai"): 1290.0,
    ("Delhi", "Hyderabad"): 1550.0,
    ("Delhi", "Kolkata"): 1470.0,
    ("Delhi", "Mumbai"): 1420.0,
    ("Hyderabad", "Kolkata"): 1500.0,
    ("Hyderabad", "Mumbai"): 710.0,
    ("Kolkata", "Mumbai"): 1950.0,
}


def get_hub_distance_km(origin: str, destination: str):
    o = (origin or "").strip().lower()
    d = (destination or "").strip().lower()
    if not o or not d:
        return None
    if o == d:
        return 15.0
    for (src, dst), km in HUB_DISTANCES_KM.items():
        s_low = src.lower()
        d_low = dst.lower()
        if (s_low == o and d_low == d) or (s_low == d and d_low == o):
            return float(km)
    return None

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
        computed_distance = get_hub_distance_km(self.origin, self.destination)
        if computed_distance is not None:
            self.distance_km = computed_distance
        elif self.distance_km in (None, 0, 0.0):
            self.distance_km = 500.0

        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.shipment_id}: "
            f"{self.origin} -> {self.destination} "
            f"({self.risk_level})"
        )



class BugReport(models.Model):
    section = models.CharField(max_length=100, default="+ New shipment")
    reporter_email = models.EmailField(max_length=150, blank=True, default="")
    summary = models.CharField(max_length=200)
    steps_to_reproduce = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.section}] {self.summary}"
