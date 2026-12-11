
import json
from pathlib import Path
import joblib
import pandas as pd

from .features import prepare_features


class DelayPredictorService:
    _pipeline = None
    _metadata = None

    ARTIFACTS_DIR = (
        Path(__file__).resolve().parents[3]
        / "ml_pipeline"
        / "artifacts"
    )

    @classmethod
    def load_artifacts(cls):
        if cls._pipeline is None:
            model_path = (
                cls.ARTIFACTS_DIR
                / "delivery_delay_model.joblib"
            )
            cls._pipeline = joblib.load(model_path)

        if cls._metadata is None:
            meta_path = (
                cls.ARTIFACTS_DIR
                / "model_metadata.json"
            )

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

        input_df = pd.DataFrame([
            {
                "origin": origin,
                "destination": destination,
                "carrier": carrier,
                "weather_condition": weather_condition,
                "distance_km": float(distance_km),
                "shipment_created_at": shipment_created_at,
                "planned_eta": planned_eta,
            }
        ])

        X = prepare_features(input_df)

        prediction = float(
            cls._pipeline.predict(X)[0]
        )

        return round(prediction, 2)
