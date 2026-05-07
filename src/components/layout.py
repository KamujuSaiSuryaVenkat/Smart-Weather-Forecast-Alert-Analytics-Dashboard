from __future__ import annotations

from datetime import datetime

import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html

from src.config import DEFAULT_CITY, REFRESH_INTERVAL_MS


def _threshold_input(label: str, input_id: str, value: float, step: float = 1.0) -> dbc.Col:
    return dbc.Col(
        dbc.Card(
            dbc.CardBody(
                [
                    html.Div(label, className="section-label"),
                    dbc.Input(id=input_id, type="number", value=value, step=step, className="threshold-input"),
                ]
            ),
            className="shadow-card threshold-card",
        ),
        xs=12,
        sm=6,
        lg=3,
    )


def build_layout() -> dbc.Container:
    return dbc.Container(
        fluid=True,
        className="app-shell px-3 px-lg-4 py-3",
        children=[
            dcc.Store(id="selected-city-store", data=DEFAULT_CITY),
            dcc.Store(id="latest-data-store"),
            dcc.Download(id="download-report"),
            dcc.Interval(id="refresh-interval", interval=REFRESH_INTERVAL_MS, n_intervals=0),
            dbc.Row(
                [
                    dbc.Col(
                        [
                            html.Div("Smart Weather Forecast & Alert Analytics Dashboard", className="hero-title"),
                            html.Div(
                                "Real-time weather intelligence, automated alerts, and forecast analytics in one production-style workspace.",
                                className="hero-subtitle",
                            ),
                        ],
                        md=8,
                    ),
                    dbc.Col(
                        [
                            html.Div(id="last-updated-text", className="status-pill"),
                            dbc.Button("Download CSV Report", id="download-button", color="info", className="mt-3 download-btn"),
                        ],
                        md=4,
                        className="text-md-end mt-3 mt-md-0",
                    ),
                ],
                className="align-items-center mb-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.Div("City Search", className="section-label"),
                                    dbc.InputGroup(
                                        [
                                            dbc.Input(id="city-input", value=DEFAULT_CITY, placeholder="Enter city name", className="city-input"),
                                            dbc.Button("Search", id="search-city-button", color="primary", className="search-btn"),
                                        ]
                                    ),
                                    html.Div(id="status-banner", className="mt-3"),
                                    html.Div(id="city-title", className="city-title mt-2"),
                                    html.Div(
                                        "The dashboard auto-refreshes on interval and keeps a CSV trail of reports and alerts.",
                                        className="helper-text mt-2",
                                    ),
                                ]
                            ),
                            className="shadow-card",
                        ),
                        lg=5,
                    ),
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.Div("Alert Threshold Settings", className="section-label"),
                                    dbc.Row(
                                        [
                                            _threshold_input("Temperature High (C)", "temp-high-input", 35, 0.5),
                                            _threshold_input("Temperature Low (C)", "temp-low-input", 5, 0.5),
                                            _threshold_input("Humidity High (%)", "humidity-high-input", 80, 1),
                                            _threshold_input("Rain Alert (mm)", "rain-threshold-input", 2, 0.5),
                                        ],
                                        className="g-3",
                                    ),
                                ]
                            ),
                            className="shadow-card",
                        ),
                        lg=7,
                        className="mt-3 mt-lg-0",
                    ),
                ],
                className="g-3 mb-3",
            ),
            dbc.Row(dbc.Col(html.Div(id="current-weather-panel"), className="mb-3")),
            dbc.Row(dbc.Col(html.Div(id="kpi-row"), className="mb-3")),
            dbc.Row(
                [
                    dbc.Col(dcc.Graph(id="temperature-chart", className="chart-card shadow-card"), lg=6, className="mb-3"),
                    dbc.Col(dcc.Graph(id="humidity-chart", className="chart-card shadow-card"), lg=6, className="mb-3"),
                ],
                className="g-3",
            ),
            dbc.Row(
                [
                    dbc.Col(dcc.Graph(id="conditions-chart", className="chart-card shadow-card"), lg=6, className="mb-3"),
                    dbc.Col(dcc.Graph(id="rain-chart", className="chart-card shadow-card"), lg=6, className="mb-3"),
                ],
                className="g-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.Div("Active Alerts", className="section-label"),
                                    dash_table.DataTable(
                                        id="alert-table",
                                        data=[],
                                        columns=[],
                                        page_size=6,
                                        sort_action="native",
                                        style_as_list_view=True,
                                        style_table={"overflowX": "auto"},
                                        style_header={
                                            "backgroundColor": "#0f172a",
                                            "color": "#e2e8f0",
                                            "fontWeight": "700",
                                            "border": "none",
                                        },
                                        style_cell={
                                            "backgroundColor": "#111827",
                                            "color": "#e5eef9",
                                            "border": "1px solid rgba(148, 163, 184, 0.12)",
                                            "padding": "10px",
                                            "whiteSpace": "normal",
                                            "height": "auto",
                                        },
                                        style_data_conditional=[
                                            {"if": {"filter_query": '{severity} = "high"'}, "backgroundColor": "rgba(251, 113, 133, 0.15)"},
                                            {"if": {"filter_query": '{severity} = "medium"'}, "backgroundColor": "rgba(245, 158, 11, 0.15)"},
                                        ],
                                    ),
                                ]
                            ),
                            className="shadow-card",
                        ),
                        lg=6,
                    ),
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.Div("Alert History Log", className="section-label"),
                                    dash_table.DataTable(
                                        id="alert-history-table",
                                        data=[],
                                        columns=[],
                                        page_size=6,
                                        sort_action="native",
                                        style_as_list_view=True,
                                        style_table={"overflowX": "auto"},
                                        style_header={
                                            "backgroundColor": "#0f172a",
                                            "color": "#e2e8f0",
                                            "fontWeight": "700",
                                            "border": "none",
                                        },
                                        style_cell={
                                            "backgroundColor": "#111827",
                                            "color": "#e5eef9",
                                            "border": "1px solid rgba(148, 163, 184, 0.12)",
                                            "padding": "10px",
                                            "whiteSpace": "normal",
                                            "height": "auto",
                                        },
                                    ),
                                ]
                            ),
                            className="shadow-card",
                        ),
                        lg=6,
                    ),
                ],
                className="g-3 mb-4",
            ),
            html.Footer(
                [
                    html.Div("Built with Python, Dash, Plotly, Pandas, Requests, and Bootstrap styling.", className="footer-copy"),
                    html.Div(f"Last page shell render: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", className="footer-copy muted"),
                ],
                className="page-footer pb-4",
            ),
        ],
    )
