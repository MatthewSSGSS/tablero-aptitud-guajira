"""Tablero: aptitud del suelo para carne bovina en pastoreo, La Guajira."""
import json
import os

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dash_table, dcc, html

with open("aptitud_guajira.geojson", encoding="utf-8") as f:
    GEO = json.load(f)

df = pd.DataFrame([{"id": z["id"], **z["properties"]} for z in GEO["features"]])
ORDEN = ["Aptitud alta", "Aptitud media", "Aptitud baja", "Exclusión legal", "No apta"]
COLORES = {
    "Aptitud alta": "#1a7f4e",
    "Aptitud media": "#7fbf7b",
    "Aptitud baja": "#e6c35c",
    "Exclusión legal": "#7b6ca8",
    "No apta": "#d9d4cc",
}
APTAS = ORDEN[:3]
TOTAL = df["ha"].sum()

app = Dash(__name__, title="Aptitud ganadera en La Guajira")
server = app.server  # lo usa gunicorn


def miles(n):
    return f"{n:,.0f}".replace(",", ".")


def dato(valor, texto):
    return html.Div([html.Div(valor, className="valor"), html.Div(texto, className="texto")], className="dato")


app.layout = html.Main([
    html.H1("¿Dónde se puede criar ganado en La Guajira?"),
    html.P("Aptitud del suelo para producir carne bovina en pastoreo, por municipio."),
    html.Div([
        html.Label("Municipio", htmlFor="municipio"),
        dcc.Dropdown(["Todos"] + sorted(df["municipio"].unique()), "Todos", id="municipio", clearable=False),
    ], className="filtro"),
    html.Div(id="datos", className="datos"),
    dcc.Graph(id="mapa", config={"displayModeBar": False}),
    html.H2("Hectáreas por aptitud"),
    dcc.Graph(id="barras", config={"displayModeBar": False}),
    html.H2("Municipios con más tierra apta"),
    dash_table.DataTable(
        id="tabla",
        columns=[{"name": n, "id": i} for n, i in
                 [("Municipio", "municipio"), ("Área (ha)", "total"), ("Apta (ha)", "apta"), ("% apta", "pct")]],
        style_cell={"fontFamily": "Segoe UI, system-ui, sans-serif", "padding": "8px", "textAlign": "left"},
        style_header={"fontWeight": "600"},
        style_as_list_view=True,
    ),
    html.Footer("Fuente: zonificación de aptitud para carne bovina en pastoreo, La Guajira (Datos Abiertos Colombia)."),
])


def resumen(d):
    t = d.groupby("municipio")["ha"].sum().rename("total").to_frame()
    t["apta"] = d[d["aptitud"].isin(APTAS)].groupby("municipio")["ha"].sum()
    t = t.fillna(0).sort_values("apta", ascending=False).reset_index()
    t["pct"] = (100 * t["apta"] / t["total"]).map(lambda x: f"{x:.1f} %".replace(".", ","))
    t["total"], t["apta"] = t["total"].map(miles), t["apta"].map(miles)
    return t.to_dict("records")


@app.callback(
    Output("datos", "children"), Output("mapa", "figure"), Output("barras", "figure"), Output("tabla", "data"),
    Input("municipio", "value"),
)
def actualizar(municipio):
    d = df if municipio == "Todos" else df[df["municipio"] == municipio]
    area, apta = d["ha"].sum(), d.loc[d["aptitud"].isin(APTAS), "ha"].sum()
    alta = d.loc[d["aptitud"] == "Aptitud alta", "ha"].sum()
    datos = [
        dato(f"{miles(area)} ha", "analizadas"),
        dato(f"{100 * apta / area:.1f} %".replace(".", ","), "con alguna aptitud"),
        dato(f"{miles(alta)} ha", "de aptitud alta"),
    ]

    mapa = px.choropleth_map(
        d, geojson=GEO, locations="id", color="aptitud", color_discrete_map=COLORES,
        category_orders={"aptitud": ORDEN}, hover_name="municipio",
        hover_data={"id": False, "aptitud": True, "ha": ":,.0f"},
        labels={"aptitud": "Aptitud", "ha": "Hectáreas"},
        center={"lat": 11.45, "lon": -72.45}, zoom=7.1, opacity=0.8, map_style="carto-positron", height=560,
    )
    mapa.update_traces(marker_line_width=0)
    mapa.update_layout(margin=dict(l=0, r=0, t=0, b=0), legend=dict(x=0.01, y=0.99, bgcolor="rgba(255,255,255,.85)"))

    suma = d.groupby("aptitud", as_index=False)["ha"].sum()
    suma["texto"] = [f"{miles(h)} ha · {round(100 * h / area)} %" for h in suma["ha"]]
    barras = px.bar(suma, x="ha", y="aptitud", color="aptitud", text="texto", orientation="h",
                    color_discrete_map=COLORES, category_orders={"aptitud": ORDEN}, height=300)
    barras.update_traces(textposition="auto")
    barras.update_layout(showlegend=False, plot_bgcolor="white", margin=dict(l=0, r=0, t=5, b=0),
                         xaxis=dict(visible=False), yaxis_title=None)
    return datos, mapa, barras, resumen(d)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8050)))
