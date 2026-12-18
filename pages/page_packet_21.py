import dash
import dash_bootstrap_components as dbc
from dash import html, dcc, Input, Output, callback, State, no_update
import dash_ag_grid as dag
import plotly.express as px
import polars as pl
import plotly.graph_objects as go
from utils.data_loader import dataset_loader


dash.register_page(
    __name__, path="/portfolio/page-packet_21", name="Пацієнти з ВІЛ та діагнозом B20"
)

# Directory containing the dataset files to read for packet_21
base_lf = dataset_loader("packet_21")  # turn DataFrame into LazyFrame

area = (
    base_lf.select(pl.col("residence_area"))
    .unique()
    .sort("residence_area")
    # Execute the lazy query plan and materiali"xxxxxxxxxllkkl"""';;ze the DataFrame
    .collect()
    .to_series()
    .to_list()
)

columnDefs = [
    {"field": "residence_area", "headerName": "Область"},
    {"field": "edrpou_count", "headerName": "Кількість медичних закладів"},
    {"field": "patient_count", "headerName": "Кількість пацієнтів", "sort": "desc"},
    {
        "field": "event_count",
        "headerName": "Кількість взаємодій з пацієнтами у медичному закладі",
    },
]

layout = html.Div(
    children=[
        html.Div(
            [
                html.H2("Пацієнти які лікувались за діагнозом ВІЛ у 2026 році"),
                html.A("Технічна документація", 
                       href="https://olekoval.github.io/resume-docs/",
                       target="_blank",
                       rel="noopener noreferrer",
                )
            ]
        ),
        dbc.Tabs(
            active_tab="graph-tab",
            children=[
                dbc.Tab(
                    label="Графік",
                    tab_id="graph-tab",
                    active_label_class_name="bg-primary text-white",
                    children=[
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Card(
                                            [
                                                dbc.CardHeader(
                                                    "Виберіть області зі списку",
                                                    className="bg-light text-primary fw-bold text-center",
                                                ),
                                                dbc.CardBody(
                                                    children=[
                                                        html.Small(
                                                            "Клацніть поза списком, щоб закрити його",
                                                            className="text-muted text-center fst-italic d-block mb-2",
                                                            style={
                                                                "fontSize": "14px",
                                                                "opacity": 0.6,
                                                            },
                                                        ),
                                                        dcc.Dropdown(
                                                            options=area,
                                                            value=area,
                                                            id="areas",
                                                            closeOnSelect=False,
                                                            multi=True,
                                                            clearable=True,
                                                            placeholder="Оберіть області",
                                                            style={"fontSize": "12px"},
                                                        ),
                                                        html.Div(
                                                            id="value_dropdown",
                                                            style={
                                                                "fontSize": "10px",
                                                                "fontWeight": "bold",
                                                            },
                                                            className="mt-5",
                                                        ),
                                                    ],
                                                ),
                                            ],
                                            className="mt-3 shadow-sm border-0 rounded-4 overflow-hidden",
                                            color="secondary",  # theme colour for the card border/header
                                            outline=True,  # outline only, body stays white
                                        )
                                    ],
                                    xs=12,  # Full width (12 cols) on mobile screens (<768px)
                                    lg=2,  # 2 cols wide on medium and larger screens (>=768px)
                                ),
                                dbc.Col(
                                    dbc.Card(
                                        dcc.Graph(
                                            id="main-chart-graph",
                                        ),
                                        className="mt-3 shadow-sm border-0 rounded-4 overflow-hidden",
                                        # color="secondary",  # theme colour for the card border/header
                                        # outline=True,  # outline only, body stays white
                                    ),
                                    xs=12,  # Full width (12 cols) on mobile screens (<768px)
                                    lg=6,  # 10 cols wide on medium and larger screens (>=768px)
                                ),
                                dbc.Col(
                                    dbc.Card(
                                        dcc.Graph(id="sub-chart-graph"),
                                        className="mt-3 shadow-sm border-0 rounded-4 overflow-hidden",
                                    ),
                                    xs=12,
                                    lg=4,
                                ),
                            ]
                        ),
                        dbc.Row(
                            [
                                dbc.Col(
                                    dbc.Card(
                                        dag.AgGrid(
                                            id="tabl-area",
                                            columnDefs=columnDefs,
                                            rowData=[],  # <-- приймає рядки з даними від callback (df.to_dicts())
                                            columnSize="sizeToFit",  # <-- розтягує стовпці на всю ширину
                                            defaultColDef={
                                                "wrapHeaderText": True,  # переносити текст заголовка по словах
                                                "autoHeaderHeight": True,  # висота заголовка підлаштовується під кількість рядків
                                            },
                                            dashGridOptions={
                                                "getRowId": {
                                                    "function": "params.data.residence_area"
                                                },
                                                "rowSelection": {  # параметри які відповідають за виділення рядка:
                                                    "mode": "singleRow",  # один рядок;
                                                    "checkboxes": False,  # без чекбоксів
                                                    "enableClickSelection": True,  # вибір кліком по рядку
                                                },
                                                # themeBalham theme of the table
                                                "theme": {
                                                    "function": (
                                                        "themeBalham.withParams({"
                                                        "accentColor: '#18BC9C', "
                                                        "headerBackgroundColor: '#ECF0F1', "
                                                        "headerTextColor: '#2C3E50', "
                                                        "headerFontWeight: 700, "
                                                        "oddRowBackgroundColor: '#f8f9fa', "
                                                        "selectedRowBackgroundColor: 'rgba(24, 188, 156, 0.25)', "  # підсвітка вибраного рядка
                                                        "rowHoverColor: 'rgba(44, 62, 80, 0.08)', "  # (необов'язково) підсвітка при наведенні
                                                        "fontFamily: 'Lato, sans-serif', "
                                                        "fontSize: 13"
                                                        "})"
                                                    )
                                                },
                                            },  # end of dashGridOptions
                                        ),  # end of dag.AgGrid
                                        className="mt-3 shadow-sm border-0 rounded-4 overflow-hidden",
                                    ),
                                    xs=12,
                                    lg={"size": 6, "offset": 2},
                                ),
                                dbc.Col(
                                    dbc.Card(
                                        dcc.Graph(id="region-selected-detail-graph"),
                                        className="mt-3 shadow-sm border-0 rounded-4 overflow-hidden",
                                    ),
                                    xs=12,
                                    lg=4,
                                ),  # close dbc.Col
                            ],
                        ),
                    ],
                ),
                dbc.Tab(
                    label="Опис",
                    tab_id="description-tab",
                    active_label_class_name="bg-primary text-white",
                ),
            ],
        ),
    ]
)


def get_area_df(area_list):
    # Aggregate metrics per residence area for the given list of areas
    return (
        base_lf.filter(  # LazyFrame loaded at the start of the script
            pl.col("residence_area").is_in(area_list)
        )
        .group_by("residence_area")
        .agg(
            pl.col("edrpou").n_unique().alias("edrpou_count"),
            pl.col("patient_id").n_unique().alias("patient_count"),
            pl.col("event_id").count().alias("event_count"),
        )
        .sort("residence_area")
        .collect()
    )


def empty_figure(message="Оберіть область у таблиці"):
    # Empty figure with a hint text instead of blank axes
    fig = go.Figure()
    fig.update_layout(
        template="plotly_white",
        xaxis={"visible": False},
        yaxis={"visible": False},
        annotations=[{"text": message, "showarrow": False, "font": {"size": 16}}],
    )
    return fig


@callback(
    Output("value_dropdown", "children"),
    Output("tabl-area", "rowData"),
    Output("tabl-area", "selectedRows"),
    Input("areas", "value"),
)
def update_area(selected_areas):
    """Rebuild the table data and the default selection for the chosen areas.

    Args:
        selected_areas: Values of the areas dropdown; empty means all areas.

    Returns:
        Tuple of (areas text, table rows, default selected row).
    """
    area_list = selected_areas or area
    df = get_area_df(area_list)

    return (
        ", ".join(name.title() for name in area_list),
        df.to_dicts(),  # Data for building the table
        df.sort("patient_count", descending=True)
        .head(1)
        .to_dicts(),  # default selection
    )


@callback(
    Output("main-chart-graph", "figure"),
    Input("areas", "value"),
    Input("tabl-area", "selectedRows"),
)
def update_chart(selected_areas, selected_rows):
    area_list = selected_areas or area
    df = get_area_df(area_list)

    # Area selected in the AgGrid table (None if nothing is selected)
    selected_area = selected_rows[0]["residence_area"] if selected_rows else None

    # Same bubble scaling as px size_max=60: one sizeref shared by all traces
    max_events = df["event_count"].max() or 1
    sizeref = 2.0 * max_events / (60**2)

    fig = go.Figure()
    # Draw the selected area last, so its bubble and label are on top of the overlapping ones
    rows = sorted(
        df.iter_rows(named=True),
        key=lambda r: r["residence_area"] == selected_area,  # False first, True last
    )
    # One trace per area, so each area gets its own colour (like color= in px)
    for row in rows:
        fig.add_trace(
            go.Scatter(
                x=[row["patient_count"]],
                y=[row["edrpou_count"]],
                mode="markers+text",
                name=row["residence_area"],
                # Label only for the area selected in the table
                text=[
                    (
                        row["residence_area"]
                        if row["residence_area"] == selected_area
                        else ""
                    )
                ],
                textposition="top center",  # label on top of the bubble
                textfont=dict(size=12, color="black"),
                # 2D customdata, so clickData returns a list: customdata[0] == area name
                customdata=[[row["residence_area"]]],
                marker=dict(
                    size=[row["event_count"]],
                    sizemode="area",
                    sizeref=sizeref,
                    sizemin=4,
                    opacity=0.8,  # slightly transparent, so overlapped bubbles stay visible
                ),
                cliponaxis=False,  # trace-level property: do not clip labels near the plot edges
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Кількість пацієнтів=%{x}<br>"
                    "Кількість закладів=%{y}<br>"
                    "Кількість подій=%{marker.size}"
                    "<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        title=dict(
            text="Пацієнти та медичні заклади за областями",
            subtitle=dict(text="Розмір бульбашки — кількість взаємодій з пацієнтами"),
            x=0.5,
        ),
        margin=dict(l=40, r=10, t=60, b=40),
        xaxis_title="Кількість пацієнтів",
        yaxis_title="Кількість закладів",
    )

    return fig


@callback(
    Output("sub-chart-graph", "figure"),
    Input("tabl-area", "selectedRows"),
)
def update_sub_chart(selected_rows):
    if not selected_rows:
        return empty_figure()

    area_name = selected_rows[0]["residence_area"]
    df = (
        base_lf.filter(pl.col("residence_area") == area_name)
        .group_by("patient_id")
        .agg(pl.col("age_years").max())
        .collect()
    )

    fig = px.histogram(
        df,
        x="age_years",
        template="plotly_white",
        labels={"age_years": "Вік, років", "count": "Кількість"},
        title=area_name,
    )
    fig.update_layout(showlegend=False, margin=dict(l=40, r=10, t=30, b=40))
    fig.update_yaxes(title_text="Кількість пацієнтів")

    return fig


@callback(
    Output("tabl-area", "selectedRows", allow_duplicate=True),
    Input("main-chart-graph", "clickData"),
    State("tabl-area", "rowData"),
    prevent_initial_call=True,
)
def sync_table_selection_from_chart(click_data, row_data):
    if not click_data or not row_data:
        return no_update

    points = click_data.get("points") or []
    customdata = points[0].get("customdata") if points else None
    if not customdata:
        return no_update

    clicked_area = customdata[0]
    matched_rows = [
        row for row in row_data if row.get("residence_area") == clicked_area
    ]

    return matched_rows if matched_rows else no_update


@callback(
    Output("region-selected-detail-graph", "figure"),
    Input(
        "tabl-area", "selectedRows"
    ),  # list of dicts, e.g. [{"residence_area": "М.КИЇВ", ...}]
)
def detail_region(selected_rows):
    # Nothing selected: show an empty figure with a hint
    if not selected_rows:
        return empty_figure()

    # selectedRows is a list, take the first (and only) selected row
    area_name = selected_rows[0]["residence_area"]

    df = (
        base_lf.filter(pl.col("residence_area") == area_name)
        .group_by("edrpou")
        .agg(pl.col("patient_id").n_unique().alias("patient_count"))
        .sort(
            "patient_count"
        )  # ascending: in a horizontal bar the last row is drawn on top
        .collect()
        # .tail(20)  # optional: keep only the top-20 facilities if there are too many bars
    )

    fig = px.bar(
        df,
        x="patient_count",
        y="edrpou",
        orientation="h",  # horizontal bars
        template="plotly_white",
        title=area_name,
        labels={"patient_count": "Кількість пацієнтів", "edrpou": "ЄДРПОУ"},
    )
    # Treat edrpou as a category, otherwise Plotly may place the codes on a numeric axis
    fig.update_yaxes(type="category")
    fig.update_layout(showlegend=False, margin=dict(l=40, r=10, t=30, b=40))

    return fig
