"""Minimal Dash app to prove the float.js drift on a handful of nodes."""
from dash import Dash, Input, Output, _dash_renderer
import dash_cytoscape as cyto
import dash_mantine_components as dmc

_dash_renderer._set_react_version("19.2.4")
app = Dash(__name__)

app.layout = dmc.MantineProvider(
    dmc.Container(
        [
            dmc.Title("Float Demo", order=2),
            dmc.Text("tapped (none)", id="tapped-node", mb="sm"),
            cyto.Cytoscape(
                id="flow-map",
                layout={"name": "preset"},
                style={"width": "100%", "height": "500px"},
                autoungrabify=True,
                userZoomingEnabled=False,
                userPanningEnabled=False,
                stylesheet=[
                    {
                        "selector": "node",
                        "style": {
                            "label": "data(label)",
                            "background-color": "#4263eb",
                            "color": "#fff",
                            "text-valign": "center",
                            "text-halign": "center",
                            "font-size": "12px",
                        },
                    },
                    {
                        "selector": "node[kind = 'team']",
                        "style": {
                            "background-color": "#e03131",
                            "width": 60,
                            "height": 60,
                        },
                    },
                    {
                        "selector": "edge",
                        "style": {"line-color": "#adb5bd", "width": 2},
                    },
                ],
                elements=[
                    {
                        "data": {"id": "team", "label": "Team", "kind": "team", "hx": 200, "hy": 150},
                        "position": {"x": 200, "y": 150},
                    },
                    {
                        "data": {"id": "a", "label": "Node A", "hx": 50, "hy": 100},
                        "position": {"x": 50, "y": 100},
                    },
                    {
                        "data": {"id": "b", "label": "Node B", "hx": 50, "hy": 200},
                        "position": {"x": 50, "y": 200},
                    },
                    {
                        "data": {"id": "c", "label": "Node C", "hx": 350, "hy": 80},
                        "position": {"x": 350, "y": 80},
                    },
                    {
                        "data": {"id": "d", "label": "Node D", "hx": 350, "hy": 220},
                        "position": {"x": 350, "y": 220},
                    },
                    {"data": {"source": "team", "target": "a"}},
                    {"data": {"source": "team", "target": "b"}},
                    {"data": {"source": "c", "target": "team"}},
                    {"data": {"source": "d", "target": "team"}},
                ],
            ),
        ],
        size="md",
        py="lg",
    )
)


@app.callback(Output("tapped-node", "children"), Input("flow-map", "tapNodeData"))
def show_tapped(node):
    if node is None:
        return "tapped (none)"
    return f"tapped {node['id']}"


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8051)