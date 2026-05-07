from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src.config import REPORTS_DIR

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
WEATHER_REPORT_FILE = REPORTS_DIR / "weather_reports.csv"
ALERT_HISTORY_FILE = REPORTS_DIR / "alert_history.csv"


def _append_dataframe(frame: pd.DataFrame, path: Path) -> None:
    if frame.empty:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = path.exists()
    frame.to_csv(path, mode="a", index=False, header=not file_exists)


def save_weather_report(city: str, source: str, current: dict, forecast_df: pd.DataFrame, summary: dict) -> pd.DataFrame:
    snapshot_time = datetime.now(timezone.utc).isoformat()
    records = []

    records.append(
        {
            "record_type": "current",
            "snapshot_time": snapshot_time,
            "city": city,
            "source": source,
            "forecast_time": snapshot_time,
            "temp_c": current.get("temp_c"),
            "feels_like_c": current.get("feels_like_c"),
            "humidity_pct": current.get("humidity_pct"),
            "pressure_hpa": current.get("pressure_hpa"),
            "wind_speed_mps": current.get("wind_speed_mps"),
            "rain_mm": current.get("rain_1h_mm"),
            "weather_main": current.get("weather_main"),
            "weather_description": current.get("weather_description"),
            "avg_temp_c": summary.get("avg_temp_c"),
            "min_temp_c": summary.get("min_temp_c"),
            "max_temp_c": summary.get("max_temp_c"),
            "avg_humidity_pct": summary.get("avg_humidity_pct"),
            "total_rain_mm": summary.get("total_rain_mm"),
            "trend": summary.get("trend"),
            "peak_condition": summary.get("peak_condition"),
        }
    )

    if not forecast_df.empty:
        for _, row in forecast_df.iterrows():
            records.append(
                {
                    "record_type": "forecast",
                    "snapshot_time": snapshot_time,
                    "city": city,
                    "source": source,
                    "forecast_time": row.get("forecast_time"),
                    "temp_c": row.get("temp_c"),
                    "feels_like_c": row.get("feels_like_c"),
                    "humidity_pct": row.get("humidity_pct"),
                    "pressure_hpa": row.get("pressure_hpa"),
                    "wind_speed_mps": row.get("wind_speed_mps"),
                    "rain_mm": row.get("rain_3h_mm"),
                    "weather_main": row.get("weather_main"),
                    "weather_description": row.get("weather_description"),
                    "avg_temp_c": summary.get("avg_temp_c"),
                    "min_temp_c": summary.get("min_temp_c"),
                    "max_temp_c": summary.get("max_temp_c"),
                    "avg_humidity_pct": summary.get("avg_humidity_pct"),
                    "total_rain_mm": summary.get("total_rain_mm"),
                    "trend": summary.get("trend"),
                    "peak_condition": summary.get("peak_condition"),
                }
            )

    report_df = pd.DataFrame.from_records(records)
    _append_dataframe(report_df, WEATHER_REPORT_FILE)
    return report_df


def save_alert_history(alerts: list[dict]) -> pd.DataFrame:
    if not alerts:
        return pd.DataFrame(columns=["city", "alert_time", "source_time", "alert_type", "severity", "message"])
    frame = pd.DataFrame.from_records(alerts)
    _append_dataframe(frame, ALERT_HISTORY_FILE)
    return frame


def load_alert_history(limit: int = 25) -> pd.DataFrame:
    if not ALERT_HISTORY_FILE.exists():
        return pd.DataFrame(columns=["city", "alert_time", "source_time", "alert_type", "severity", "message"])
    frame = pd.read_csv(ALERT_HISTORY_FILE)
    if frame.empty:
        return frame
    if "alert_time" in frame:
        frame["alert_time"] = pd.to_datetime(frame["alert_time"], errors="coerce")
        frame = frame.sort_values("alert_time", ascending=False)
    return frame.head(limit)


def dataframe_to_records(frame: pd.DataFrame) -> list[dict]:
    if frame.empty:
        return []
    converted = frame.copy()
    for column in converted.columns:
        if pd.api.types.is_datetime64_any_dtype(converted[column]):
            converted[column] = converted[column].dt.strftime("%Y-%m-%d %H:%M:%S")
    return converted.to_dict(orient="records")
