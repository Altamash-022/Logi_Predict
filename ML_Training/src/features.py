
import pandas as pd

CATEGORICAL_FEATURES = [
    "origin",
    "destination",
    "carrier",
    "weather_condition"
]

NUMERIC_FEATURES = [
    "distance_km",
    "planned_lead_hours",
    "created_hour",
    "created_dayofweek",
    "created_month"
]

FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES


def prepare_features(df):
    df = df.copy()

    created = pd.to_datetime(
        df["shipment_created_at"],
        errors="coerce"
    )

    planned = pd.to_datetime(
        df["planned_eta"],
        errors="coerce"
    )

    df["planned_lead_hours"] = (
        planned - created
    ).dt.total_seconds() / 3600

    df["created_hour"] = created.dt.hour
    df["created_dayofweek"] = created.dt.dayofweek
    df["created_month"] = created.dt.month

    return df[FEATURES]
