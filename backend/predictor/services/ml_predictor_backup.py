import json
from pathlib import Path
import joblib
import pandas as pd


class DelayPredictorService:
    _pipeline = None
    _metadata = None

    ARTIFACTS_DIR = (
        Path(__file__).resolve().parents[3] / "ml_pipeline" / "artifacts"
    )

    @classmethod
    def load_artifacts(cls):
        if cls._pipeline is None:
            model_path = cls.ARTIFACTS_DIR / "delay_xgb_pipeline.joblib"
            cls._pipeline = joblib.load(model_path)
        if cls._metadata is None:
            meta_path = cls.ARTIFACTS_DIR / "model_metadata.json"
            with open(meta_path, "r", encoding="utf-8") as f:
                cls._metadata = json.load(f)

    @classmethod
    def get_metadata(cls) -> dict:
        cls.load_artifacts()
        return cls._metadata

    @classmethod
    def predict_delay(
        cls,
        origin: str,
        destination: str,
        carrier: str,
        weather_condition: str,
        distance_km: float,
        warehouse_processing_hours: float,
        historical_carrier_delay_avg: float,
        shipment_created_at,
        planned_eta,
    ) -> float:
        cls.load_artifacts()

        created_dt = pd.to_datetime(shipment_created_at)
        planned_dt = pd.to_datetime(planned_eta)
        planned_transit_hours = max(
            0.5, (planned_dt - created_dt).total_seconds() / 3600.0
        )

        input_df = pd.DataFrame(
            [
                {
                    "origin": origin,
                    "destination": destination,
                    "carrier": carrier,
                    "weather_condition": weather_condition,
                    "distance_km": float(distance_km),
                    "warehouse_processing_hours": float(warehouse_processing_hours),
                    "historical_carrier_delay_avg": float(historical_carrier_delay_avg),
                    "planned_transit_hours": float(planned_transit_hours),
                    "dispatch_hour": int(created_dt.hour),
                    "dispatch_dayofweek": int(created_dt.day_of_week),
                    "is_weekend": int(created_dt.day_of_week >= 5),
                }
            ]
        )

        pred = float(cls._pipeline.predict(input_df)[0])
        return round(max(0.0, pred), 2)
