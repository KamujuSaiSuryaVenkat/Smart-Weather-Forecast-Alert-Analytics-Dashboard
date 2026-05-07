from __future__ import annotations

from datetime import datetime, timedelta, timezone
import random

import pandas as pd


def build_demo_bundle(city: str) -> dict:
    now = datetime.now(timezone.utc)
    seed = abs(hash(city.lower())) % 10000
    random.seed(seed)

    base_temp = 18 + (seed % 12)
    humidity = 45 + (seed % 35)
    wind_speed = round(1.8 + (seed % 6) * 0.7, 1)
    pressure = 1008 + (seed % 12)
    feels_like = round(base_temp + random.uniform(-1.5, 2.8), 1)
    weather_main = "Clear" if seed % 3 else "Clouds"
    description = "clear sky" if weather_main == "Clear" else "scattered clouds"

    current = {
        "city": city,
        "country": "DEMO",
        "timestamp": now.isoformat(),
        "datetime": now.strftime("%Y-%m-%d %H:%M"),
        "temp_c": round(base_temp, 1),
        "feels_like_c": feels_like,
        "humidity_pct": humidity,
        "pressure_hpa": pressure,
        "wind_speed_mps": wind_speed,
        "wind_deg": 180,
        "rain_1h_mm": round(random.uniform(0, 3), 1) if seed % 5 == 0 else 0.0,
        "weather_main": weather_main,
        "weather_description": description,
        "icon": "01d" if weather_main == "Clear" else "03d",
    }

    forecast_rows = []
    for index in range(1, 41):
        forecast_time = now + timedelta(hours=index * 3)
        temp = base_temp + random.uniform(-4.5, 5.5)
        humidity_value = max(20, min(98, humidity + random.randint(-15, 15)))
        rain_mm = round(max(0, random.gauss(1.2 if seed % 5 == 0 else 0.3, 0.8)), 1)
        rain_prob = max(0, min(100, 20 + random.randint(0, 65) if rain_mm > 0.3 else random.randint(0, 25)))
        weather_main_item = random.choice(["Clear", "Clouds", "Rain", "Thunderstorm"])
        description_item = {
            "Clear": "clear sky",
            "Clouds": "broken clouds",
            "Rain": "light rain",
            "Thunderstorm": "thunderstorm",
        }[weather_main_item]
        forecast_rows.append(
            {
                "forecast_time": forecast_time.isoformat(),
                "forecast_label": forecast_time.strftime("%a %H:%M"),
                "temp_c": round(temp, 1),
                "feels_like_c": round(temp + random.uniform(-1.0, 1.5), 1),
                "humidity_pct": humidity_value,
                "pressure_hpa": pressure + random.randint(-5, 5),
                "wind_speed_mps": round(max(0.0, wind_speed + random.uniform(-1.3, 1.8)), 1),
                "rain_3h_mm": rain_mm,
                "rain_probability_pct": rain_prob,
                "weather_main": weather_main_item,
                "weather_description": description_item,
            }
        )

    forecast_df = pd.DataFrame(forecast_rows)
    return {
        "source": "demo",
        "city": city,
        "country": "DEMO",
        "current": current,
        "forecast_rows": forecast_df.to_dict(orient="records"),
        "retrieved_at": now.isoformat(),
        "note": "Demo data generated locally because no API key or API failure was detected.",
    }
