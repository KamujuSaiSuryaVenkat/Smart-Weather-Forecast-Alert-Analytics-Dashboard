from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

PRIMARY = "#7dd3fc"
SECONDARY = "#34d399"
ACCENT = "#f59e0b"
DANGER = "#fb7185"
TEXT = "#e5eef9"
MUTED = "#94a3b8"
BG = "#0f172a"
GRID = "rgba(148, 163, 184, 0.18)"


def _base_layout(fig: go.Figure, title: str, subtitle: str) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=60, b=20),
        height=360,
        title=dict(text=f"{title}<br><span style='font-size:12px;color:{MUTED}'>{subtitle}</span>", x=0.02, xanchor="left"),
        font=dict(color=TEXT, family="Inter, Segoe UI, sans-serif"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID)
    return fig


def _safe_frame(frame: pd.DataFrame) -> pd.DataFrame:
    if frame is None or frame.empty:
        return pd.DataFrame(columns=["forecast_time", "forecast_label", "temp_c", "humidity_pct", "rain_3h_mm", "rain_probability_pct", "weather_main"])
    safe = frame.copy()
    for column in ["forecast_time", "forecast_label", "temp_c", "feels_like_c", "humidity_pct", "rain_3h_mm", "rain_probability_pct", "weather_main", "weather_description"]:
        if column not in safe:
            safe[column] = 0 if column not in {"forecast_label", "weather_main", "weather_description"} else "Unknown"
    if "forecast_time" in safe:
        safe["forecast_time"] = pd.to_datetime(safe["forecast_time"], errors="coerce")
        safe = safe.sort_values("forecast_time")
    return safe


def build_temperature_chart(frame: pd.DataFrame, city: str, current_temp: float) -> go.Figure:
    data = _safe_frame(frame)
    fig = go.Figure()
    if not data.empty:
        fig.add_trace(
            go.Scatter(
                x=data["forecast_time"],
                y=data["temp_c"],
                mode="lines+markers",
                name="Forecast Temp",
                line=dict(color=PRIMARY, width=3),
                marker=dict(size=7),
                hovertemplate="%{x|%a %d %b %H:%M}<br>Temp: %{y:.1f} C<extra></extra>",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=data["forecast_time"],
                y=data["feels_like_c"],
                mode="lines",
                name="Feels Like",
                line=dict(color=SECONDARY, width=2, dash="dot"),
                hovertemplate="%{x|%a %d %b %H:%M}<br>Feels like: %{y:.1f} C<extra></extra>",
            )
        )
    fig.add_hline(y=current_temp, line_width=1.5, line_dash="dash", line_color=ACCENT, annotation_text="Current Temp")
    fig = _base_layout(fig, f"Temperature Trend for {city}", "Current and forecast temperature analytics")
    fig.update_yaxes(title_text="Celsius")
    return fig


def build_humidity_chart(frame: pd.DataFrame, city: str) -> go.Figure:
    data = _safe_frame(frame)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    if not data.empty:
        fig.add_trace(
            go.Scatter(
                x=data["forecast_time"],
                y=data["humidity_pct"],
                mode="lines+markers",
                name="Humidity",
                line=dict(color=SECONDARY, width=3),
                marker=dict(size=7),
            ),
            secondary_y=False,
        )
        fig.add_trace(
            go.Bar(
                x=data["forecast_time"],
                y=data.get("rain_probability_pct", 0),
                name="Rain Probability",
                marker_color=ACCENT,
                opacity=0.45,
            ),
            secondary_y=True,
        )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=60, b=20),
        height=360,
        title=dict(text=f"Humidity and Rain Probability for {city}", x=0.02, xanchor="left"),
        font=dict(color=TEXT, family="Inter, Segoe UI, sans-serif"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(gridcolor=GRID)
    fig.update_yaxes(title_text="Humidity %", secondary_y=False, gridcolor=GRID)
    fig.update_yaxes(title_text="Rain Probability %", secondary_y=True, range=[0, 100])
    return fig


def build_conditions_chart(frame: pd.DataFrame, city: str) -> go.Figure:
    data = _safe_frame(frame)
    if data.empty or "weather_main" not in data:
        data = pd.DataFrame({"weather_main": ["Unknown"], "count": [1]})
    else:
        data = data.groupby("weather_main", as_index=False).size().sort_values("size", ascending=False)
        data.rename(columns={"size": "count"}, inplace=True)
    palette = [PRIMARY, SECONDARY, ACCENT, DANGER]
    fig = go.Figure(
        data=[
            go.Bar(
                x=data["weather_main"],
                y=data["count"],
                marker_color=[palette[index % len(palette)] for index in range(len(data))],
                text=data["count"],
                textposition="outside",
            )
        ]
    )
    fig = _base_layout(fig, f"Forecast Condition Mix for {city}", "Most frequent weather conditions in the forecast window")
    fig.update_yaxes(title_text="Occurrences")
    return fig


def build_rain_chart(frame: pd.DataFrame, city: str) -> go.Figure:
    data = _safe_frame(frame)
    fig = go.Figure()
    if not data.empty:
        fig.add_trace(
            go.Bar(
                x=data["forecast_time"],
                y=data.get("rain_3h_mm", 0),
                name="Rain mm",
                marker_color=DANGER,
                opacity=0.75,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=data["forecast_time"],
                y=data.get("rain_probability_pct", 0),
                name="Rain Probability",
                mode="lines+markers",
                line=dict(color=ACCENT, width=2),
            )
        )
    fig = _base_layout(fig, f"Rain and Storm Risk for {city}", "Precipitation volume and probability")
    fig.update_yaxes(title_text="Rain mm / Probability %")
    return fig
