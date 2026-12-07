# CeroAlCubo: ¿Qué puedo cocinar con lo que tengo?

Asistente contra el desperdicio de alimentos: a partir de los ingredientes que el usuario tiene en casa, propone recetas, indica qué ingredientes le faltan y calcula la lista de la compra con productos del supermercado Consum.

Proyecto de Adquisición y Transmisión de Datos (ATD), Grado en Ciencia de Datos.

## Equipo

- Anna Molina Belda
- Paula Calpe Mínguez
- Leire Sánchez García

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `servidor/` | Servidor TCP (`servidor_tcp.py`), lógica de consulta (`consultas.py`, `consultas_integrado.ipynb`) y las seis tablas CSV finales |
| `cliente/` | Cliente TCP (`cliente_tcp.py`) |
| `pipeline_datos/scraping/` | Scraping de recetas (El Periódico, Consumer Eroski, Lecturas) y de productos de Consum (`urls.py`, `categorias.py`, `scraper_selenium.py`) |
| `pipeline_datos/limpieza/` | Unificación de recetas, historiales de OpenRefine y generación de tablas (`json_to_csv.py`, `generar_tablas.py`, `id_product.py`) |
| `pipeline_datos/asociacion/` | Asociación entre ingredientes y productos (`asociar_ingredientes_productos.py`, `normalizacion.py`, `coincidencias_revisadas.csv`) |
| `pipeline_datos/data/` | Datos en bruto (`raw/`) y limpios (`clean/`) |
| `exploracion_y_descartes/` | Prototipo inicial (`programaConsulta1.py`) y prueba con la fuente descartada Directo al Paladar |

## Ejecución de la aplicación

```bash
pip install -r requirements.txt

# Terminal 1: servidor (puerto 10000)
cd servidor
python servidor_tcp.py

# Terminal 2: cliente (desde la raíz del repositorio)
python cliente/cliente_tcp.py
```

El cliente pide los ingredientes separados por comas, muestra las cinco recetas que mejor se ajustan y, tras elegir una, la lista de la compra con el precio total.

Protocolo (una petición por conexión, respuesta JSON en una línea):

- `BUSCAR;ing1,ing2,...`
- `COMPRAR;id_receta;ing1,ing2,...`

## Regenerar los datos

Las tablas finales ya están en `servidor/`. Para regenerarlas:

1. **Scraping** (`pipeline_datos/scraping/`): cuadernos de recetas y, para Consum, `urls.py`, `categorias.py` y `scraper_selenium.py`.
2. **Limpieza** (`pipeline_datos/limpieza/`): `unificar_todas_recetas.ipynb` y `json_to_csv.py`; después, los historiales de `openrefine/` se aplican en OpenRefine (Deshacer/Rehacer > Aplicar).
3. **Tablas**: `python pipeline_datos/limpieza/generar_tablas.py` crea `recetas.csv`, `ingredientes.csv` y `receta_ingrediente.csv` en `servidor/`.
4. **Asociación**: `cd pipeline_datos/asociacion` y `python asociar_ingredientes_productos.py` crea `ingrediente_producto.csv`, que se copia a `servidor/`.

Resultado de la asociación: 9.888 pares ingrediente-producto y un 89,1 % de cobertura de usos de ingredientes en recetas.

## Limitaciones

- El 10,9 % de los usos de ingredientes no tiene producto asociado en Consum.
- La búsqueda es por palabras y no reconoce sinónimos fuera del diccionario.
- Se compra un envase por ingrediente, sin ajustar por cantidades.
- Los precios son los del momento del scraping.

## Uso de IA

Los archivos generados total o parcialmente con IA lo indican en su cabecera.

## Nota sobre el scraping

Los datos se obtuvieron solo con fines académicos, de páginas públicas, con pausas entre peticiones y sin datos personales.
