from __future__ import annotations

import dash
import dash_bootstrap_components as dbc

from src.callbacks import register_callbacks
from src.components.layout import build_layout


def create_app() -> dash.Dash:
    app = dash.Dash(
        __name__,
        external_stylesheets=[dbc.themes.CYBORG],
        suppress_callback_exceptions=False,
        title="Smart Weather Forecast & Alert Analytics Dashboard",
    )
    app.layout = build_layout()
    register_callbacks(app)
    return app
