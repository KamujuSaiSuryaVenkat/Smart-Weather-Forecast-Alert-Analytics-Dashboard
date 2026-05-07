from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd


SEVERE_CONDITIONS = {"thunderstorm", "squall", "tornado"}


def build_thresholds(temp_high: float, temp_low: float, humidity_high: float, rain_threshold: float) -> dict:
    return {
        "temp_high": float(temp_high),
        "temp_low": float(temp_low),
        "humidity_high": float(humidity_high),
        "rain_threshold": float(rain_threshold),
    }


def evaluate_alerts(city: str, current: dict, forecast_df: pd.DataFrame, thresholds: dict) -> list[dict]:
    alerts: list[dict] = []
    now = datetime.now(timezone.utc).isoformat()

    def add_alert(alert_type: str, severity: str, message: str, source_time: str | None = None) -> None:
        alerts.append(
            {
                "city": city,
                "alert_time": now,
                "source_time": source_time or now,
                "alert_type": alert_type,
                "severity": severity,
                "message": message,
            }
        )

    current_temp = float(current.get("temp_c", 0.0))
    current_humidity = float(current.get("humidity_pct", 0.0))
    current_rain = float(current.get("rain_1h_mm", 0.0))
    weather_main = str(current.get("weather_main", "")).lower()

    if current_temp >= thresholds["temp_high"]:
        add_alert("temperature", "high", f"Current temperature is {current_temp:.1f} C, above the high threshold of {thresholds['temp_high']:.1f} C.")
    if current_temp <= thresholds["temp_low"]:
        add_alert("temperature", "low", f"Current temperature is {current_temp:.1f} C, below the low threshold of {thresholds['temp_low']:.1f} C.")
    if current_humidity >= thresholds["humidity_high"]:
        add_alert("humidity", "high", f"Humidity is {current_humidity:.0f}%, above the threshold of {thresholds['humidity_high']:.0f}%.")
    if current_rain >= thresholds["rain_threshold"]:
        add_alert("rain", "medium", f"Rain detected at {current_rain:.1f} mm. Threshold is {thresholds['rain_threshold']:.1f} mm.")
    if any(condition in weather_main for condition in SEVERE_CONDITIONS):
        add_alert("storm", "high", f"Severe weather detected: {current.get('weather_description', 'storm conditions')}")

    if not forecast_df.empty:
        if "rain_3h_mm" in forecast_df:
            rain_forecast = forecast_df[forecast_df["rain_3h_mm"] >= thresholds["rain_threshold"]]
            for _, row in rain_forecast.head(5).iterrows():
                add_alert(
                    "forecast rain",
                    "medium",
                    f"Forecast rain of {row['rain_3h_mm']:.1f} mm expected around {row['forecast_label']}.",
                    row.get("forecast_time"),
                )
        if "weather_main" in forecast_df:
            storm_forecast = forecast_df[forecast_df["weather_main"].str.lower().isin(SEVERE_CONDITIONS)]
            for _, row in storm_forecast.head(5).iterrows():
                add_alert(
                    "forecast storm",
                    "high",
                    f"{row['weather_main']} expected around {row['forecast_label']}: {row['weather_description']}.",
                    row.get("forecast_time"),
                )

    return alerts
