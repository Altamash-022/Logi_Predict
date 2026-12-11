from datetime import timedelta
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone
from predictor.models import Carrier, Shipment


class LogiPredictTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.carrier = Carrier.objects.create(
            name="BlueDart Express",
            historical_delay_avg=3.2,
            reliability_score=85.0,
        )
        now = timezone.now()
        self.risky_shipment = Shipment.objects.create(
            shipment_id="SHP-TEST-01",
            shipment_created_at=now,
            origin="Kolkata",
            destination="Delhi",
            carrier=self.carrier,
            distance_km=1480.0,
            weather_condition="Storm",
            planned_eta=now + timedelta(hours=28),
            warehouse_processing_hours=3.5,
            historical_carrier_delay_avg=3.2,
            predicted_delay_hours=5.4,
        )

    def test_dashboard_loads_and_shows_shipment(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SHP-TEST-01")
        self.assertContains(response, "AT RISK")

    def test_risk_level_auto_classification(self):
        self.assertEqual(self.risky_shipment.risk_level, "AT_RISK")

    def test_reroute_updates_status(self):
        response = self.client.post(
            reverse("reroute_shipment", args=[self.risky_shipment.pk])
        )
        self.assertEqual(response.status_code, 302)
        self.risky_shipment.refresh_from_db()
        self.assertEqual(self.risky_shipment.status, "REROUTED")
        self.assertTrue(len(self.risky_shipment.reroute_notes) > 0)