from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(slots=True)
class WeatherAnalytics:
    city: str
    current: dict
    forecast_df: pd.DataFrame

    def summary(self) -> dict:
        frame = self.forecast_df.copy()
        if frame.empty:
            frame = pd.DataFrame([self.current])

        temp_series = frame["temp_c"] if "temp_c" in frame else pd.Series([self.current.get("temp_c", 0.0)])
        humidity_series = frame["humidity_pct"] if "humidity_pct" in frame else pd.Series([self.current.get("humidity_pct", 0.0)])
        rain_series = frame["rain_3h_mm"] if "rain_3h_mm" in frame else pd.Series([self.current.get("rain_1h_mm", 0.0)])

        temp_delta = float(temp_series.iloc[-1] - temp_series.iloc[0]) if len(temp_series) > 1 else 0.0
        trend = "rising" if temp_delta > 0.5 else "falling" if temp_delta < -0.5 else "stable"

        return {
            "city": self.city,
            "avg_temp_c": round(float(temp_series.mean()), 1),
            "min_temp_c": round(float(temp_series.min()), 1),
            "max_temp_c": round(float(temp_series.max()), 1),
            "avg_humidity_pct": round(float(humidity_series.mean()), 1),
            "max_rain_mm": round(float(rain_series.max()), 1),
            "total_rain_mm": round(float(rain_series.sum()), 1),
            "temp_delta_c": round(temp_delta, 1),
            "trend": trend,
            "peak_condition": self._peak_condition(),
        }

    def _peak_condition(self) -> str:
        if self.forecast_df.empty or "weather_main" not in self.forecast_df:
            return self.current.get("weather_main", "Unknown")
        counts = self.forecast_df["weather_main"].value_counts()
        return str(counts.index[0]) if not counts.empty else self.current.get("weather_main", "Unknown")

    def chart_dataframe(self) -> pd.DataFrame:
        frame = self.forecast_df.copy()
        if frame.empty:
            frame = pd.DataFrame([self.current])
        if "forecast_time" in frame:
            frame["forecast_time"] = pd.to_datetime(frame["forecast_time"])
            frame = frame.sort_values("forecast_time")
        return frame
