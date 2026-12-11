
import pandas as pd
import joblib

from pathlib import Path
from features import prepare_features

# STEP 1: Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR / "models/delivery_delay_model.joblib"
)

# STEP 2: Load trained model
model = joblib.load(MODEL_PATH)


# STEP 3: Prediction function
def predict_shipment(shipment):

    df = pd.DataFrame([shipment])

    # Feature engineering
    X = prepare_features(df)

    # Predict delay
    delay_hours = float(model.predict(X)[0])

    # Convert planned delivery date
    planned_eta = pd.to_datetime(
        shipment["planned_eta"]
    )

    # Calculate predicted delivery date
    predicted_eta = planned_eta + pd.Timedelta(
        hours=delay_hours
    )

    # Determine delivery status
    if delay_hours > 0.5:
        status = "Delayed"

    elif delay_hours < -0.5:
        status = "Early Delivery"

    else:
        status = "On Time"

    return {
        "predicted_delay_hours": round(delay_hours, 2),
        "planned_eta": str(planned_eta),
        "predicted_eta": predicted_eta.strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "delivery_status": status
    }


# STEP 4: Test with a new shipment
if __name__ == "__main__":

    shipment = {
        "origin": "Kolkata",
        "destination": "Delhi",
        "carrier": "BlueDart",
        "distance_km": 1500,
        "weather_condition": "Rain",
        "shipment_created_at": "2026-12-04 10:00:00",
        "planned_eta": "2026-12-06 18:00:00"
    }

    result = predict_shipment(shipment)

    print("\n===== SUPPLY CHAIN DELIVERY PREDICTOR =====")

    print("\n--- SHIPMENT DETAILS ---")

    for key, value in shipment.items():
        print(f"{key}: {value}")

    print("\n--- PREDICTION RESULTS ---")

    print(
        "Predicted Delay:",
        result["predicted_delay_hours"],
        "hours"
    )

    print(
        "Planned Delivery:",
        result["planned_eta"]
    )

    print(
        "Predicted Delivery:",
        result["predicted_eta"]
    )

    print(
        "Delivery Status:",
        result["delivery_status"]
    )

    print("\nPrediction completed successfully!")
