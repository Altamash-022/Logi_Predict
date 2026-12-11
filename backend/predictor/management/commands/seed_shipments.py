from pathlib import Path
import pandas as pd
from django.core.management.base import BaseCommand
from django.utils.timezone import make_aware
from predictor.models import Carrier, Shipment
from predictor.services.ml_predictor import DelayPredictorService


class Command(BaseCommand):
    help = "Seeds Neon PostgreSQL with carriers and sample shipments from shipments_cleaned.csv"

    def handle(self, *args, **options):
        csv_path = (
            Path(__file__).resolve().parents[4]
            / "Clean Data"
            / "shipments_cleaned.csv"
        )
        df = pd.read_csv(csv_path).head(60)

        self.stdout.write("Seeding carriers and shipments into Neon PostgreSQL...")
        Shipment.objects.all().delete()

        for _, row in df.iterrows():
            carrier_obj, _ = Carrier.objects.get_or_create(
                name=row["carrier"],
                defaults={
                    "historical_delay_avg": float(row["historical_carrier_delay_avg"]),
                    "reliability_score": max(
                        60.0, round(100.0 - float(row["historical_carrier_delay_avg"]) * 4.5, 1)
                    ),
                },
            )

            created_dt = make_aware(pd.to_datetime(row["shipment_created_at"]).to_pydatetime())
            planned_dt = make_aware(pd.to_datetime(row["planned_eta"]).to_pydatetime())

            pred_delay = DelayPredictorService.predict_delay(
                origin=row["origin"],
                destination=row["destination"],
                carrier=row["carrier"],
                weather_condition=row["weather_condition"],
                distance_km=row["distance_km"],
                warehouse_processing_hours=row["warehouse_processing_hours"],
                historical_carrier_delay_avg=row["historical_carrier_delay_avg"],
                shipment_created_at=row["shipment_created_at"],
                planned_eta=row["planned_eta"],
            )

            Shipment.objects.create(
                shipment_id=row["shipment_id"],
                shipment_created_at=created_dt,
                origin=row["origin"],
                destination=row["destination"],
                carrier=carrier_obj,
                distance_km=float(row["distance_km"]),
                weather_condition=row["weather_condition"],
                planned_eta=planned_dt,
                warehouse_processing_hours=float(row["warehouse_processing_hours"]),
                historical_carrier_delay_avg=float(row["historical_carrier_delay_avg"]),
                predicted_delay_hours=pred_delay,
                actual_delay_hours=round(float(row["delay_hours"]), 2),
            )

        self.stdout.write(
            self.style.SUCCESS(f"Successfully seeded {Shipment.objects.count()} shipments!")
        )
