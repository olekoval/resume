import dash
import dash_bootstrap_components as dbc
from dash import html, dcc, Input, Output, callback
import dash_ag_grid as dag
import plotly.express as px
import polars as pl
from utils.data_loader import dataset_loader

# Directory containing the dataset files to read for packet_21
base_lf = dataset_loader("packet_21") # turn DataFrame into LazyFrame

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
        {"field": "event_count", "headerName": "Кількість взаємодій з пацієнтами у медичному закладі"}
]

dash.register_page(__name__,
                   path='/portfolio/page-packet_21',
                   name="Пацієнти з ВІЛ та діагнозом B20"
                   )

layout = html.Div(
        children=[
            html.Div([
                html.H1('This is page_packet_21 page'),
                html.Div('This is page_packet_21 page content.')
                ]),
            dbc.Tabs(active_tab="graph-tab",
                children=[
                    dbc.Tab(label="Графік",
                            tab_id="graph-tab",
                            active_label_class_name="bg-primary text-white",
                            children=[
                                dbc.Row(
                                    [
                                        dbc.Col(children=[
                                            html.P("Вибіріть області зі списку", className="mb-1 mt-2"),
                                            html.Small("Клацніть поза списком, щоб закрити його",
                                                       className="text-muted d-block mb-1"),
                                            dcc.Dropdown(
                                               options=area,
                                               value=None, # Nothing is selected initially -> displays the "All regions" placeholder
                                               id='areas',
                                               closeOnSelect=False,
                                               multi=True,
                                               clearable=True,
                                               placeholder="Усі області",
                                               style={"fontSize": "12px"},
                                               ), 
                                            html.Div(id='value_dropdown',
                                                     style={"fontSize": "12px"}),
                                        ],
                                            xs=12, # Full width (12 cols) on mobile screens (<768px)
                                            md=2   # 2 cols wide on medium and larger screens (>=768px)
                                                ),
                                        dbc.Col(children=[
                                                dcc.Graph(id="main-chart"),
                                                dag.AgGrid(
                                                    id="tabl-area",
                                                    columnDefs=columnDefs,
                                                    rowData=[],               # <-- приймає рядки з даними від callback (df.to_dicts())
                                                    columnSize="sizeToFit",   # <-- розтягує стовпці на всю ширину
                                                    defaultColDef={                                  
                                                            "wrapHeaderText": True,   # переносити текст заголовка по словах
                                                            "autoHeaderHeight": True, # висота заголовка підлаштовується під кількість рядків
                                                        },
                                                    dashGridOptions={
                                                            "rowSelection": {
                                                                "mode": "singleRow",         # один рядок; для кількох: "multiRow"
                                                                "checkboxes": False,         # без чекбоксів, вибір кліком по рядку
                                                                "enableClickSelection": True,
                                                            },
                                                    # themeBalham theme of the table        
                                                    "theme": {
                                                        "function": (
                                                              "themeBalham.withParams({"               
                                                                  "accentColor: '#18BC9C', "
                                                                  "headerBackgroundColor: '#2C3E50', "          
                                                                  "headerTextColor: '#ffffff', "                
                                                                  "headerFontWeight: 700, "                     
                                                                  "oddRowBackgroundColor: '#f8f9fa', "
                                                                  "selectedRowBackgroundColor: 'rgba(24, 188, 156, 0.25)', "  # підсвітка вибраного рядка
                                                                  "rowHoverColor: 'rgba(44, 62, 80, 0.08)', "                # (необов'язково) підсвітка при наведенні
                                                                  "fontFamily: 'Lato, sans-serif', "            
                                                                  "fontSize: 13"
                                                                  "})"
                                                         )
                                                        },
                                                     },
                                                   ),
                                                ],
                                                xs=12, # Full width (12 cols) on mobile screens (<768px)
                                                md=10  # 2 cols wide on medium and larger screens (>=768px)
                                                ),
                                    ]),
                                #dbc.Row(
                                    #[
                                        #dbc.Col(dcc.Graph(id="sub-chart"), width=10),
                                    #]),
                                ]
                            ),
                    dbc.Tab(label="Опис",
                            tab_id="description-tab",
                            active_label_class_name="bg-primary text-white")
                    ])
            ]
    )    


@callback(
        Output('main-chart', 'figure'),
        Output('value_dropdown', 'children'),
        Output('tabl-area', 'rowData'), 
        Input('areas', 'value')
)
def update_area(selected_areas):
    area_list = selected_areas or area

    df = (
            base_lf # LazyFrame loaded at the start of the script
            .filter(pl.col("residence_area").is_in(area_list))
            .group_by("residence_area")
            .agg(
                pl.col("edrpou").n_unique().alias("edrpou_count"),
                pl.col("patient_id").n_unique().alias("patient_count"),
                pl.col("event_id").count().alias("event_count")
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
        size_max=60,
        template="plotly_white",
        labels={
            "patient_count": "Кількість пацієнтів",
            "edrpou_count": "Кількість закладів",
            "event_count": "Кількість подій",
            "residence_area": "Область",
        },
    )
    fig.update_layout(legend_title_text="Область")

    
    return (
            fig,
            ", ".join(name.capitalize() for name in area_list), # [html.Div(a) for a in area_list])
            df.to_dicts(), # Data for building the table
        )
