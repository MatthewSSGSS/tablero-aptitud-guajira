"""Convierte el CSV original (18 MB) en un GeoJSON liviano para el mapa.

Une los polígonos de cada municipio que tienen la misma aptitud y simplifica
los bordes. Las hectáreas salen de la columna oficial, no del dibujo.
"""
import json
import pandas as pd
from shapely import wkt
from shapely.geometry import mapping
from shapely.ops import unary_union

TOLERANCIA = 0.002  # grados: unos 220 metros

df = pd.read_csv("datos_guajira.csv", encoding="utf-8")
df["ha"] = pd.to_numeric(df["Área (ha)"].astype(str).str.replace(",", ""))

figuras = []
for (municipio, aptitud), grupo in df.groupby(["Municipio", "Aptitud"]):
    formas = [wkt.loads(g).buffer(0).simplify(TOLERANCIA).buffer(0) for g in grupo["the_geom"]]
    union = unary_union(formas)
    texto = json.dumps(mapping(union))
    geometria = json.loads(texto, parse_float=lambda x: round(float(x), 4))
    figuras.append({
        "type": "Feature",
        "id": f"{municipio}|{aptitud}",
        "properties": {"municipio": municipio, "aptitud": aptitud, "ha": round(grupo["ha"].sum(), 2)},
        "geometry": geometria,
    })

with open("aptitud_guajira.geojson", "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": figuras}, f, ensure_ascii=False, separators=(",", ":"))
print(len(figuras), "zonas;", round(sum(x["properties"]["ha"] for x in figuras)), "ha")
