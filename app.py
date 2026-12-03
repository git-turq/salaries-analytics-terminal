from dash import Dash, _dash_renderer
_dash_renderer._set_react_version("19.2.4")
from salaries_terminal.cache import cached_flow_view
from salaries_terminal.callbacks import register_callbacks
from salaries_terminal.config import APP_TITLE, GOOGLE_FONTS_URL
from salaries_terminal.layout import build_layout

app = Dash(__name__, title=APP_TITLE, external_stylesheets=[GOOGLE_FONTS_URL])
app.layout = build_layout()
cached_flow_view("BOS", "2023-24", "2025-26", True, "For team")
register_callbacks(app)

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8051)
