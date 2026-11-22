from dash import Dash, _dash_renderer
_dash_renderer._set_react_version("19.2.4")
from salaries_terminal.config import APP_TITLE
from salaries_terminal.layout import build_layout
from salaries_terminal.callbacks import register_callbacks

app = Dash(__name__, title=APP_TITLE)
app.layout = build_layout()
register_callbacks(app)

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)