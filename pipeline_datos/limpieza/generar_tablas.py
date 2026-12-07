# Generar las tres relaciones necesarias para la consulta de recetas
# Código generado con IA

# recetas(id, titulo)
# ingredientes(id, nombre)
# receta_ingrediente(id_receta, id_ingrediente, cantidad)

import json
from pathlib import Path
import pandas as pd

# Rutas independientes de la carpeta desde la que se ejecute
PIPELINE = Path(__file__).resolve().parents[1]   # pipeline_datos/
SERVIDOR = Path(__file__).resolve().parents[2] / "servidor"

# Leer el JSON para sacar todas las recetas
with open(PIPELINE / "data/clean/recetas_unificadas.json", "r", encoding="utf-8") as archivo:
    lista_recetas = json.load(archivo)

# 1. Crear recetas.csv
ids = []
titulos = []
for id_receta, receta in enumerate(lista_recetas, start=1):
    ids.append(id_receta)
    titulos.append(receta["titulo"])

recetas = pd.DataFrame({"id": ids, "titulo": titulos})
recetas.to_csv(SERVIDOR / "recetas.csv", index=False, encoding="utf-8-sig")

# Leer los datos limpios
datos = pd.read_csv(PIPELINE / "data/clean/ingredientes_limpios_def.csv")

# Quitar filas sin nombre de ingrediente
datos = datos.dropna(subset=["nombre"])
datos["nombre"] = datos["nombre"].str.strip().str.lower()

# 2. Crear ingredientes.csv
nombres = sorted(datos["nombre"].unique())
ingredientes = pd.DataFrame({
    "id": range(1, len(nombres) + 1),
    "nombre": nombres
})
ingredientes.to_csv(SERVIDOR / "ingredientes.csv", index=False, encoding="utf-8-sig")

# 3. Crear receta_ingrediente.csv
relaciones = datos.merge(ingredientes, left_on="nombre", right_on="nombre")
relaciones = relaciones.rename(columns={"id": "id_ingrediente"})
receta_ingrediente = relaciones[["id_receta", "id_ingrediente", "cantidad"]]

# Quitar relaciones repetidas (misma receta y mismo ingrediente)
receta_ingrediente = receta_ingrediente.drop_duplicates(
    subset=["id_receta", "id_ingrediente"]
)
receta_ingrediente.to_csv(SERVIDOR / "receta_ingrediente.csv", index=False, encoding="utf-8-sig")

print("Recetas:", len(recetas))
print("Ingredientes:", len(ingredientes))
print("Relaciones:", len(receta_ingrediente))
