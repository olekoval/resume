import dash
import dash_bootstrap_components as dbc
from dash import html, dcc, Input, Output, callback
import dash_ag_grid as dag
import plotly.express as px
import polars as pl
from utils.data_loader import dataset_loader

# Directory containing the dataset files to read for packet_21
base_lf = dataset_loader("packet_21")  # turn DataFrame into LazyFrame

# Sorted list of unique region names.
# Computed once at page import and used:
#   1) as the options for dcc.Dropdown (what to offer the user);
#   2) as the default value in the callback when nothing is selected (i.e. "All regions").
area = (
    base_lf.select(pl.col("residence_area"))
    .unique()
    .sort("residence_area")
    # Execute the lazy query plan and materialize the DataFrame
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

dash.register_page(
    __name__, path="/portfolio/page-packet_21", name="Пацієнти з ВІЛ та діагнозом B20"
)

layout = html.Div(
    children=[
        html.Div(
            [
                html.H1("This is page_packet_21 page"),
                html.Div("This is page_packet_21 page content."),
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
                                            className="mt-3 shadow-sm",
                                            color="secondary",  # theme colour for the card border/header
                                            outline=True,  # outline only, body stays white
                                        )
                                    ],
                                    xs=12,  # Full width (12 cols) on mobile screens (<768px)
                                    md=2,  # 2 cols wide on medium and larger screens (>=768px)
                                ),
                                dbc.Col(
                                    dbc.Card(
                                        dcc.Graph(
                                            id="main-chart-graph",
                                            clickData={
                                                "points": [{"customdata": ["М.КИЇВ"]}]
                                            },
                                        ),
                                        className="mt-3 shadow-sm border-0",
                                        # color="secondary",  # theme colour for the card border/header
                                        # outline=True,  # outline only, body stays white
                                    ),
                                    xs=12,  # Full width (12 cols) on mobile screens (<768px)
                                    md=6,  # 10 cols wide on medium and larger screens (>=768px)
                                ),
                                dbc.Col(
                                    dbc.Card(
                                        dcc.Graph(id="sub-chart-graph"),
                                        className="mt-3 shadow-sm border-0",
                                    ),
                                    xs=12,
                                    md=4,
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
                                                "rowSelection": {
                                                    "mode": "singleRow",  # один рядок; для кількох: "multiRow"
                                                    "checkboxes": False,  # без чекбоксів, вибір кліком по рядку
                                                    "enableClickSelection": True,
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
                                        ),
                                        className="mt-3 shadow-sm border-0",
                                    ),
                                    xs=12,
                                    md={"size": 6, "offset": 2},
                                ),
                                dbc.Col(
                                    dbc.Card(
                                        dcc.Graph(id="region-selected-detail-graph"),
                                        className="mt-3 shadow-sm border-0",
                                    ),
                                    xs=12,
                                    md=4,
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


@callback(
    Output("main-chart-graph", "figure"),
    Output("value_dropdown", "children"),
    Output("tabl-area", "rowData"),
    Output("tabl-area", "selectedRows"),
    Input("areas", "value"),
)
def update_area(selected_areas):
    area_list = selected_areas or area

    df = (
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

    fig = px.scatter(
        df,
        x="patient_count",
        y="edrpou_count",
        size="event_count",
        color="residence_area",
        hover_name="residence_area",
        custom_data=["residence_area"],  # makes the area name available in clickData
        size_max=60,
        template="plotly_white",
        labels={
            "patient_count": "Кількість пацієнтів",
            "edrpou_count": "Кількість закладів",
            "event_count": "Кількість подій",
            "residence_area": "Область",
        },
    )
    fig.update_layout(
        showlegend=False, margin=dict(l=40, r=10, t=30, b=40)
    )  # (legend_title_text="Область")

    return (
        fig,
        ", ".join(
            name.capitalize() for name in area_list
        ),  # [html.Div(a) for a in area_list])
        df.to_dicts(),  # Data for building the table
        df.sort("patient_count", descending=True).head(1).to_dicts(),
    )


@callback(
    Output("sub-chart-graph", "figure"),
    Input("main-chart-graph", "clickData"),
)
def update_sub_chart(click_data):
    # customdata is a list, so take the first element
    area_name = click_data["points"][0]["customdata"][0]
    df = (
        base_lf.filter(  # LazyFrame loaded at the start of the script
            pl.col("residence_area") == area_name
        )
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
    Output("region-selected-detail-graph", "figure"),
    Input(
        "tabl-area", "selectedRows"
    ),  # list of dicts, e.g. [{"residence_area": "М.КИЇВ", ...}]
)
def detail_region(selected_rows):
    # Nothing selected yet (e.g. rows are not loaded): do not redraw
    ##    if not selected_rows:
    ##        raise dash.exceptions.PreventUpdate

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
