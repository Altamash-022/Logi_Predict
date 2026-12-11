import random
from datetime import datetime


class MockWeatherService:
    """Simulates an open-source weather API (e.g., OpenWeatherMap) for destination hubs."""

    CITY_PROFILES = {
        "Mumbai": {"weights": [0.45, 0.35, 0.05, 0.15], "temp_range": (26, 33)},
        "Bengaluru": {"weights": [0.60, 0.25, 0.10, 0.05], "temp_range": (20, 29)},
        "Delhi": {"weights": [0.50, 0.10, 0.30, 0.10], "temp_range": (12, 38)},
        "Kolkata": {"weights": [0.45, 0.30, 0.10, 0.15], "temp_range": (24, 35)},
        "Chennai": {"weights": [0.55, 0.30, 0.02, 0.13], "temp_range": (27, 36)},
        "Pune": {"weights": [0.65, 0.25, 0.05, 0.05], "temp_range": (21, 32)},
        "Hyderabad": {"weights": [0.65, 0.20, 0.05, 0.10], "temp_range": (23, 35)},
        "Patna": {"weights": [0.45, 0.15, 0.30, 0.10], "temp_range": (14, 36)},
    }

    CONDITIONS = ["Clear", "Rain", "Fog", "Storm"]

    @classmethod
    def get_route_weather(cls, destination: str, override_condition: str = None) -> dict:
        profile = cls.CITY_PROFILES.get(
            destination, {"weights": [0.55, 0.20, 0.15, 0.10], "temp_range": (20, 34)}
        )

        if override_condition and override_condition in cls.CONDITIONS:
            condition = override_condition
        else:
            condition = random.choices(cls.CONDITIONS, weights=profile["weights"], k=1)[0]

        temp_c = random.randint(*profile["temp_range"])
        visibility_map = {
            "Clear": "10.0 km (Optimal)",
            "Rain": "4.2 km (Wet Roads)",
            "Fog": "0.8 km (Low Visibility)",
            "Storm": "1.5 km (Severe Alert)",
        }

        return {
            "city": destination,
            "condition": condition,
            "temperature_c": temp_c,
            "visibility": visibility_map.get(condition, "8.0 km"),
            "source": "MockOpenWeather-v1",
            "fetched_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
