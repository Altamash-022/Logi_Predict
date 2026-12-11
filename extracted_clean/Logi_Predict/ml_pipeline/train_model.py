import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "Clean Data" / "shipments_cleaned.csv"
ARTIFACTS_DIR = BASE_DIR / "ml_pipeline" / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extracts temporal and transit features without target leakage."""
    data = df.copy()
    created_dt = pd.to_datetime(data["shipment_created_at"])
    planned_dt = pd.to_datetime(data["planned_eta"])

    data["dispatch_hour"] = created_dt.dt.hour
    data["dispatch_dayofweek"] = created_dt.dt.dayofweek
    data["is_weekend"] = (created_dt.dt.dayofweek >= 5).astype(int)
    data["planned_transit_hours"] = (
        (planned_dt - created_dt).dt.total_seconds() / 3600.0
    ).clip(lower=0.5)

    return data


def main():
    print(f"Loading dataset from: {DATA_PATH}")
    df = pd.read_csv(DATA_PATH)
    df = engineer_features(df)

    categorical_cols = ["origin", "destination", "carrier", "weather_condition"]
    numerical_cols = [
        "distance_km",
        "warehouse_processing_hours",
        "historical_carrier_delay_avg",
        "planned_transit_hours",
        "dispatch_hour",
        "dispatch_dayofweek",
        "is_weekend",
    ]
    target_col = "delay_hours"

    X = df[categorical_cols + numerical_cols]
    y = df[target_col]

    # Chronological-aware or random split (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )

    # Multi-modal preprocessing: One-Hot Encode categorical + Scale numerical
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                categorical_cols,
            ),
            ("num", StandardScaler(), numerical_cols),
        ]
    )

    # XGBoost Regressor tuned for tabular logistics data
    xgb_model = XGBRegressor(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="reg:squarederror",
        random_state=42,
        n_jobs=-1,
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", xgb_model),
        ]
    )

    print("Training XGBoost multi-modal pipeline...")
    pipeline.fit(X_train, y_train)

    # Evaluate on holdout test set
    preds = np.maximum(0, pipeline.predict(X_test))  # Delays cannot be negative
    mae = mean_absolute_error(y_test, preds)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    r2 = r2_score(y_test, preds)

    print("\n--- Model Evaluation Results ---")
    print(f"MAE  (Mean Absolute Error): {mae:.3f} hours")
    print(f"RMSE (Root Mean Sq Error):  {rmse:.3f} hours")
    print(f"R2 Score:                   {r2:.4f}")

    # Save the fitted pipeline
    model_path = ARTIFACTS_DIR / "delay_xgb_pipeline.joblib"
    joblib.dump(pipeline, model_path)
    print(f"\nSaved model pipeline to: {model_path}")

    # Save carrier averages & valid choices for Django dropdowns and seeding
    carrier_stats = (
        df.groupby("carrier")["historical_carrier_delay_avg"].mean().round(2).to_dict()
    )
    metadata = {
        "origins": sorted(df["origin"].dropna().unique().tolist()),
        "destinations": sorted(df["destination"].dropna().unique().tolist()),
        "carriers": sorted(df["carrier"].dropna().unique().tolist()),
        "weather_conditions": sorted(
            df["weather_condition"].dropna().unique().tolist()
        ),
        "carrier_avg_delays": carrier_stats,
        "metrics": {"mae": round(mae, 3), "rmse": round(rmse, 3), "r2": round(r2, 4)},
    }

    meta_path = ARTIFACTS_DIR / "model_metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved metadata to: {meta_path}")


if __name__ == "__main__":
    main()