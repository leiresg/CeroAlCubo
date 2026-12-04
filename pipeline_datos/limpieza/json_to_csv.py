# A partir del JSON de recetas, creamos un csv con los atributos ["id_receta", "titulo", "ingrediente_original"]

import json
import csv

# Leemos el JSON
with open("data/clean/recetas_unificadas.json", "r", encoding="utf-8") as archivo:
    recetas = json.load(archivo)

# Creamos el CSV provisional de recetas
with open("data/clean/ingredientes_originales.csv", "w", newline="", encoding="utf-8-sig") as archivo:

    writer = csv.writer(archivo)

    # Escribimos los nombres de los atributos
    writer.writerow(["id_receta", "titulo", "ingrediente_original"])

    # Recorremos las recetas
    for id_receta, receta in enumerate(recetas, start=1):

        titulo = receta["titulo"]

        for ingrediente in receta["ingredientes"]:
            writer.writerow([
                id_receta,
                titulo,
                ingrediente
            ])

