# ¿Dónde se puede criar ganado en La Guajira?

Tablero interactivo con la aptitud del suelo para producir carne bovina en pastoreo, municipio por municipio. Lo hice para la clase de Visualización de Datos de la Universidad del Norte.

![Vista del tablero](figuras/tablero.png)

## Qué muestra

- De 2.061.936 hectáreas, solo el **9,5 %** tiene alguna aptitud y el **4,2 %** aptitud alta.
- **Uribia y Manaure** no tienen tierra apta.
- **Riohacha y San Juan del Cesar** suman el 45 % de toda la tierra apta.

Se puede filtrar por municipio. El análisis completo, con gráficas y conclusiones, está en [aptitud-ganadera-guajira](https://github.com/MatthewSSGSS/aptitud-ganadera-guajira).

## Datos

Zonificación de aptitud para carne bovina en pastoreo en La Guajira, de [Datos Abiertos Colombia](https://www.datos.gov.co): 2.299 polígonos en 15 municipios.

El archivo original pesa 18 MB y hacía lento el mapa. `preparar_datos.py` une los polígonos por municipio y aptitud, simplifica los bordes (unos 220 m) y lo deja en 0,5 MB. Las hectáreas siguen siendo las oficiales.

## Cómo abrirlo

```bash
pip install -r requirements.txt
python app.py
```

Luego entra a <http://localhost:8050>. En un servidor: `gunicorn app:server`.

**Herramientas:** Python, Dash, Plotly, pandas, Shapely.

---

*In English: interactive dashboard of land suitability for cattle grazing in La Guajira, Colombia, built from 2,299 official polygons.*
