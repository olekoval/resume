import dash
import dash_bootstrap_components as dbc
from dash import Dash, html, dcc, Input, Output


app = Dash(__name__, 
           use_pages=True,
           external_stylesheets=[dbc.themes.FLATLY]
           )

server = app.server

navbar = dbc.NavbarSimple(
        children=[
            dbc.NavItem(dbc.NavLink("Резюме", href="/", active="exact")),
            dbc.NavItem(dbc.NavLink("Портфоліо", href="/portfolio", active="exact")),
            ],
        brand="Олег Коваль",
        brand_href="/",
        color="primary",
        dark=True,
        expand="md",
        className="shadow-sm mb-3",
        )

app.layout = html.Div(id="page-wrapper", children=[
    # Tracks the current URL so the callback can react to page changes
    dcc.Location(id="url"),
    navbar,
    dbc.Container(
    dash.page_container
    ),
])


# Set gray background only for the /portfolio/page-packet_21 page
@app.callback(
    Output("page-wrapper", "style"),
    Input("url", "pathname"),
)
def set_page_background(pathname):
    if pathname == "/portfolio/page-packet_21":
        # Light gray fill across the full viewport height
        return {"backgroundColor": "#f8f9fa", "minHeight": "100vh"}
    # Default: no custom style for other pages
    return {}


if __name__ == '__main__':
    app.run(debug=True)
