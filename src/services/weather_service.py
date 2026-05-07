from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from src.services.openweather_client import OpenWeatherClient, WeatherAPIError
from src.utils.demo_data import build_demo_bundle


class WeatherService:
    def __init__(self, client: OpenWeatherClient | None = None) -> None:
        self.client = client or OpenWeatherClient()

    @staticmethod
    def _normalize_current(city: str, payload: dict) -> dict:
        weather_items = payload.get("weather", [{}])
        weather = weather_items[0] if weather_items else {}
        main = payload.get("main", {})
        wind = payload.get("wind", {})
        rain = payload.get("rain", {}) or {}
        sys_info = payload.get("sys", {})
        timestamp = datetime.fromtimestamp(payload.get("dt", datetime.now(tz=timezone.utc).timestamp()), tz=timezone.utc)

        return {
            "city": payload.get("name", city),
            "country": sys_info.get("country", ""),
            "timestamp": timestamp.isoformat(),
            "datetime": timestamp.strftime("%Y-%m-%d %H:%M"),
            "temp_c": float(main.get("temp", 0.0)),
            "feels_like_c": float(main.get("feels_like", main.get("temp", 0.0))),
            "humidity_pct": float(main.get("humidity", 0.0)),
            "pressure_hpa": float(main.get("pressure", 0.0)),
            "wind_speed_mps": float(wind.get("speed", 0.0)),
            "wind_deg": float(wind.get("deg", 0.0)),
            "rain_1h_mm": float(rain.get("1h", 0.0) or 0.0),
            "weather_main": weather.get("main", "Unknown"),
            "weather_description": weather.get("description", ""),
            "icon": weather.get("icon", "01d"),
        }

    @staticmethod
    def _normalize_forecast(payload: dict) -> pd.DataFrame:
        records = []
        for item in payload.get("list", []):
            weather_items = item.get("weather", [{}])
            weather = weather_items[0] if weather_items else {}
            main = item.get("main", {})
            wind = item.get("wind", {})
            rain = item.get("rain", {}) or {}
            timestamp = datetime.fromtimestamp(item.get("dt", 0), tz=timezone.utc)
            rain_prob = float(item.get("pop", 0.0)) * 100
            records.append(
                {
                    "forecast_time": timestamp.isoformat(),
                    "forecast_label": timestamp.strftime("%a %H:%M"),
                    "temp_c": float(main.get("temp", 0.0)),
                    "feels_like_c": float(main.get("feels_like", main.get("temp", 0.0))),
                    "humidity_pct": float(main.get("humidity", 0.0)),
                    "pressure_hpa": float(main.get("pressure", 0.0)),
                    "wind_speed_mps": float(wind.get("speed", 0.0)),
                    "rain_3h_mm": float(rain.get("3h", 0.0) or 0.0),
                    "rain_probability_pct": rain_prob,
                    "weather_main": weather.get("main", "Unknown"),
                    "weather_description": weather.get("description", ""),
                }
            )
        return pd.DataFrame.from_records(records)

    def get_weather_bundle(self, city: str) -> dict:
        city = city.strip()
        if not city:
            city = "New Delhi"

        if not self.client.api_key:
            return build_demo_bundle(city)

        try:
            current_payload = self.client.fetch_current_weather(city)
            forecast_payload = self.client.fetch_forecast(city)
            current = self._normalize_current(city, current_payload)
            forecast_df = self._normalize_forecast(forecast_payload)
            return {
                "source": "openweather",
                "city": current.get("city", city),
                "country": current.get("country", ""),
                "current": current,
                "forecast_rows": forecast_df.to_dict(orient="records"),
                "retrieved_at": datetime.now(tz=timezone.utc).isoformat(),
                "note": "Live data retrieved from OpenWeatherMap.",
            }
        except WeatherAPIError as exc:
            demo_bundle = build_demo_bundle(city)
            demo_bundle["note"] = f"API fallback engaged: {exc}. Using demo data."
            return demo_bundle
