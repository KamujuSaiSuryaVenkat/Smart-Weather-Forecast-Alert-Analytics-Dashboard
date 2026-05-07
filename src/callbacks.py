from __future__ import annotations

from dash import Input, Output, State, dcc, html, no_update
import dash_bootstrap_components as dbc
import pandas as pd

from src.components.charts import build_conditions_chart, build_humidity_chart, build_rain_chart, build_temperature_chart
from src.config import DEFAULT_CITY
from src.services.alert_engine import build_thresholds, evaluate_alerts
from src.services.analytics import WeatherAnalytics
from src.services.storage import dataframe_to_records, load_alert_history, save_alert_history, save_weather_report
from src.services.weather_service import WeatherService

weather_service = WeatherService()


def _metric_card(title: str, value: str, subtitle: str, accent: str) -> dbc.Col:
    return dbc.Col(
        dbc.Card(
            dbc.CardBody(
                [
                    html.Div(title, className="metric-title"),
                    html.Div(value, className="metric-value", style={"color": accent}),
                    html.Div(subtitle, className="metric-subtitle"),
                ]
            ),
            className="shadow-card metric-card",
        ),
        xs=12,
        sm=6,
        lg=3,
    )


def _build_metric_row(summary: dict, current: dict) -> list:
    return [
        _metric_card("Current Temperature", f"{current.get('temp_c', 0.0):.1f} C", f"Feels like {current.get('feels_like_c', 0.0):.1f} C", "#7dd3fc"),
        _metric_card("Humidity", f"{current.get('humidity_pct', 0.0):.0f}%", f"Average forecast {summary.get('avg_humidity_pct', 0.0):.0f}%", "#34d399"),
        _metric_card("Wind Speed", f"{current.get('wind_speed_mps', 0.0):.1f} m/s", f"Pressure {current.get('pressure_hpa', 0.0):.0f} hPa", "#f59e0b"),
        _metric_card("Rain Outlook", f"{summary.get('total_rain_mm', 0.0):.1f} mm", f"Trend is {summary.get('trend', 'stable')}", "#fb7185"),
    ]


def _build_current_panel(city: str, current: dict, summary: dict, note: str) -> html.Div:
    icon_code = current.get("icon", "01d")
    icon_url = f"https://openweathermap.org/img/wn/{icon_code}@4x.png"
    return dbc.Card(
        dbc.CardBody(
            [
                html.Div("Current Weather Overview", className="section-label"),
                dbc.Row(
                    [
                        dbc.Col(html.Img(src=icon_url, className="weather-icon"), md=2, className="text-center"),
                        dbc.Col(
                            [
                                html.Div(f"{current.get('city', city)}, {current.get('country', '')}".strip().strip(","), className="current-city"),
                                html.Div(current.get("weather_description", "").title(), className="current-condition"),
                                html.Div(f"Updated at {current.get('datetime', '')}", className="helper-text"),
                                html.Div(note, className="api-note mt-2"),
                            ],
                            md=4,
                        ),
                        dbc.Col(
                            [
                                html.Div(f"{current.get('temp_c', 0.0):.1f} C", className="current-temp"),
                                html.Div(f"Feels like {current.get('feels_like_c', 0.0):.1f} C", className="helper-text"),
                            ],
                            md=3,
                            className="text-md-center",
                        ),
                        dbc.Col(
                            [
                                html.Div(f"Humidity: {current.get('humidity_pct', 0.0):.0f}%", className="detail-pill"),
                                html.Div(f"Wind: {current.get('wind_speed_mps', 0.0):.1f} m/s", className="detail-pill mt-2"),
                                html.Div(f"Rain: {current.get('rain_1h_mm', 0.0):.1f} mm", className="detail-pill mt-2"),
                            ],
                            md=3,
                        ),
                    ],
                    className="align-items-center g-3",
                ),
            ]
        ),
        className="shadow-card",
    )


def _build_alert_banner(alerts: list[dict], note: str) -> html.Div:
    if not alerts:
        return dbc.Alert(
            [html.Strong("All clear. "), html.Span(note)],
            color="success",
            className="shadow-card alert-banner",
        )
    top_alert = alerts[0]
    color = "danger" if top_alert["severity"] == "high" else "warning"
    return dbc.Alert(
        [
            html.Strong(f"{len(alerts)} active alert(s). "),
            html.Span(top_alert["message"]),
        ],
        color=color,
        className="shadow-card alert-banner",
    )


def _table_columns(frame: pd.DataFrame) -> list[dict]:
    if frame.empty:
        return []
    return [{"name": column.replace("_", " ").title(), "id": column} for column in frame.columns]


def register_callbacks(app):
    @app.callback(Output("selected-city-store", "data"), Input("search-city-button", "n_clicks"), State("city-input", "value"), prevent_initial_call=True)
    def update_selected_city(_, city_value):
        city = (city_value or DEFAULT_CITY).strip()
        return city or DEFAULT_CITY

    @app.callback(
        Output("city-title", "children"),
        Output("last-updated-text", "children"),
        Output("status-banner", "children"),
        Output("current-weather-panel", "children"),
        Output("kpi-row", "children"),
        Output("temperature-chart", "figure"),
        Output("humidity-chart", "figure"),
        Output("conditions-chart", "figure"),
        Output("rain-chart", "figure"),
        Output("alert-table", "data"),
        Output("alert-table", "columns"),
        Output("alert-history-table", "data"),
        Output("alert-history-table", "columns"),
        Output("latest-data-store", "data"),
        Input("refresh-interval", "n_intervals"),
        Input("selected-city-store", "data"),
        Input("temp-high-input", "value"),
        Input("temp-low-input", "value"),
        Input("humidity-high-input", "value"),
        Input("rain-threshold-input", "value"),
    )
    def refresh_dashboard(_, selected_city, temp_high, temp_low, humidity_high, rain_threshold):
        city = (selected_city or DEFAULT_CITY).strip() or DEFAULT_CITY
        thresholds = build_thresholds(temp_high or 35, temp_low or 5, humidity_high or 80, rain_threshold or 2)

        bundle = weather_service.get_weather_bundle(city)
        current = bundle.get("current", {})
        forecast_df = pd.DataFrame.from_records(bundle.get("forecast_rows", []))
        analytics = WeatherAnalytics(city=city, current=current, forecast_df=forecast_df)
        summary = analytics.summary()
        chart_df = analytics.chart_dataframe()
        alerts = evaluate_alerts(city, current, chart_df, thresholds)
        report_df = save_weather_report(city, bundle.get("source", "unknown"), current, chart_df, summary)
        save_alert_history(alerts)
        alert_history_df = load_alert_history(limit=20)

        city_title = html.Div([html.Span("Live Weather Intelligence for "), html.Strong(city)], className="city-title-inner")
        retrieved_at = bundle.get("retrieved_at", "")
        display_time = retrieved_at[:19].replace("T", " ") if retrieved_at else "unknown"
        last_updated = html.Span(f"Last update: {display_time} UTC | Source: {bundle.get('source', 'unknown')}")
        status_children = _build_alert_banner(alerts, bundle.get("note", ""))
        current_panel = _build_current_panel(city, current, summary, bundle.get("note", ""))
        kpi_row = dbc.Row(_build_metric_row(summary, current), className="g-3")

        temp_chart = build_temperature_chart(chart_df, city, float(current.get("temp_c", 0.0)))
        humidity_chart = build_humidity_chart(chart_df, city)
        conditions_chart = build_conditions_chart(chart_df, city)
        rain_chart = build_rain_chart(chart_df, city)

        alert_data = dataframe_to_records(pd.DataFrame.from_records(alerts))
        alert_columns = _table_columns(pd.DataFrame.from_records(alerts))
        history_data = dataframe_to_records(alert_history_df)
        history_columns = _table_columns(alert_history_df)

        store_payload = {
            "city": city,
            "source": bundle.get("source", "unknown"),
            "retrieved_at": bundle.get("retrieved_at", ""),
            "current": current,
            "summary": summary,
            "alerts": alerts,
            "report_records": report_df.to_dict(orient="records"),
            "history_records": history_data,
        }

        return (
            city_title,
            last_updated,
            status_children,
            current_panel,
            kpi_row,
            temp_chart,
            humidity_chart,
            conditions_chart,
            rain_chart,
            alert_data,
            alert_columns,
            history_data,
            history_columns,
            store_payload,
        )

    @app.callback(Output("download-report", "data"), Input("download-button", "n_clicks"), State("latest-data-store", "data"), prevent_initial_call=True)
    def download_report(n_clicks, latest_data):
        if not n_clicks or not latest_data:
            return no_update
        frame = pd.DataFrame.from_records(latest_data.get("report_records", []))
        if frame.empty:
            return no_update
        return dcc.send_data_frame(frame.to_csv, f"weather_report_{latest_data.get('city', 'city').replace(' ', '_').lower()}.csv", index=False)

    return app
