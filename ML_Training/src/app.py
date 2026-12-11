
import pandas as pd

from predict import predict_shipment

print("=" * 50)
print("SUPPLY CHAIN DELIVERY PREDICTOR")
print("=" * 50)

while True:

    try:

        print("\nEnter Shipment Details\n")

        origin = input("Origin City: ").strip()
        destination = input("Destination City: ").strip()
        carrier = input("Carrier Name: ").strip()

        distance = float(input("Distance (km): "))

        weather = input("Weather Condition: ").strip()

        created = input(
            "Shipment Created (YYYY-MM-DD HH:MM:SS): "
        )

        planned = input(
            "Planned ETA (YYYY-MM-DD HH:MM:SS): "
        )

        # Input validation
        if distance <= 0:
            raise ValueError("Distance must be positive.")

        if not all([origin, destination, carrier, weather]):
            raise ValueError("Shipment details cannot be empty.")

        created = pd.to_datetime(created)
        planned = pd.to_datetime(planned)

        if pd.isna(created) or pd.isna(planned):
            raise ValueError("Invalid shipment dates.")

        if planned <= created:
            raise ValueError(
                "Planned ETA must be after shipment creation."
            )

        shipment = {
            "origin": origin,
            "destination": destination,
            "carrier": carrier,
            "distance_km": distance,
            "weather_condition": weather,
            "shipment_created_at": str(created),
            "planned_eta": str(planned)
        }

        result = predict_shipment(shipment)

        print("\n" + "=" * 50)
        print("PREDICTION RESULTS")
        print("=" * 50)

        print("Origin:", origin)
        print("Destination:", destination)

        print(
            "Predicted Delay:",
            result["predicted_delay_hours"],
            "hours"
        )

        print("Planned ETA:", result["planned_eta"])
        print("Predicted ETA:", result["predicted_eta"])
        print("Status:", result["delivery_status"])

    except Exception as error:

        print("\nError:", error)

    choice = input(
        "\nPredict another shipment? (yes/no): "
    )

    if choice.strip().lower() != "yes":
        print("\nThank you!")
        break
