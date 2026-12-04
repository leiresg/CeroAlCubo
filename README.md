\# CeroAlCubo: un asistente contra el desperdicio de alimentos que aprovecha los ingredientes que ya tienes en casa y busca los que te faltan en el supermercado Consum, ajustándose a tu presupuesto.



Proyecto de Adquisición y Tratamiento de Datos (ATD) — Grado en Ciencia de Datos.



\## Equipo

\* Anna Molina Belda

\* Paula Calpe Mínguez

\* Leire Sánchez García



\## Estructura del repositorio

\* `servidor/` — Servidor TCP (`servidor\_tcp.py`), lógica de consulta (`consultas.py`) y tablas CSV del sistema.

\* `cliente/` — Aplicación cliente TCP.

\* `pipeline\_datos/` — Scripts y cuadernos de scraping, unificación y normalización.

\* `exploracion\_y\_descartes/` — Pruebas intermedias y análisis de fuentes descartadas.



\## Ejecución del servidor TCP

```bash

pip install -r requirements.txt

cd servidor

python servidor\_tcp.py

