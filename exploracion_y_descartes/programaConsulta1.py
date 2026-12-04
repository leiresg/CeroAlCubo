#Programa de prueba que usamos en una versión anterior que solo realizaba la primera consulta
# Código generado con IA
# Librería para leer los CSV y trabajar con tablas
import pandas as pd

# Librería para quitar las tildes de las palabras
import unicodedata


# ---------- 1. FUNCIONES PARA COMPARAR POR PALABRAS ----------

# Recibe un texto y devuelve el mismo texto sin tildes (ej: "calabacín" -> "calabacin")

def sin_tildes(texto):

    # Separa cada letra de su tilde (la "í" pasa a ser "i" + el signo de la tilde)
    texto = unicodedata.normalize("NFD", texto)

    # Nos quedamos solo con las letras y descartamos los signos de tilde
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


# Recibe un texto (ej: "Queso Parmesano rallado") y devuelve el CONJUNTO de sus palabras ya normalizadas:
# en minúsculas, sin tildes y con el plural sencillo quitado (ej: {"queso", "parmesano", "rallado"}).

def palabras(texto):

    # Conjunto donde iremos guardando las palabras 
    resultado = set()

    # Pasamos a minúsculas, quitamos tildes y partimos el texto en palabras
    for palabra in sin_tildes(texto.lower()).split():

        # Si la palabra tiene más de 3 letras y acaba en "s", quitamos la "s" (ej: "huevos" -> "huevo")
        # El mínimo de 3 letras evita estropear palabras cortas como "gas"
        if len(palabra) > 3 and palabra.endswith("s"):
            palabra = palabra[:-1]

        # Guardamos la palabra ya normalizada
        resultado.add(palabra)

    # Devolvemos el conjunto de palabras
    return resultado


# ---------- 2. CARGAR Y PREPARAR LOS DATOS (se hace una sola vez, al arrancar) ----------

# Leemos los tres CSV 
recetas = pd.read_csv("recetas.csv", encoding = "utf-8")
ingredientes = pd.read_csv("ingredientes.csv", encoding = "utf-8")
receta_ingrediente = pd.read_csv("receta_ingrediente.csv", encoding = "utf-8")

# Ponemos los nombres de los ingredientes en minúsculas y sin espacios sobrantes
ingredientes["nombre"] = ingredientes["nombre"].str.lower().str.strip()

# Unimos las tablas para tener, en cada fila, el nombre del ingrediente en lugar de su identificador
receta_ingrediente_2 = pd.merge(receta_ingrediente, ingredientes, left_on="id_ingrediente", right_on="id")

# Quitamos los ingredientes repetidos dentro de una misma receta
receta_ingrediente_2 = receta_ingrediente_2.drop_duplicates(subset=["id_receta", "id_ingrediente"])

# Agrupamos por receta: {id_receta: [nombres de sus ingredientes]}
ingredientes_por_receta = receta_ingrediente_2.groupby("id_receta")["nombre"].apply(list).to_dict()

# Diccionario {id_receta: título} para sacar el título de cada receta a partir de su id
titulos = recetas.set_index("id")["titulo"].to_dict()

# Diccionario {nombre del ingrediente: conjunto de sus palabras normalizadas}.
# Se calcula UNA sola vez aquí, para no repetir el trabajo en cada búsqueda
palabras_de = {}
for nombre in ingredientes["nombre"].tolist():
    palabras_de[nombre] = palabras(nombre)


# ---------- 3. FUNCIÓN DE BÚSQUEDA ----------

# Recibe el nombre de un ingrediente de una receta y la lista de lo que tiene el usuario
# Devuelve True si el usuario tiene ese ingrediente y False si no.

def tiene_ingrediente(nombre, disponibles):

    # Recorremos cada cosa que ha escrito el usuario
    for mio in disponibles:

        # Coincide si TODAS las palabras de lo que escribió están dentro de las del ingrediente
        if mio <= palabras_de[nombre]:
            return True

    # Si no ha coincidido con nada, el usuario no lo tiene
    return False


# Recibe una lista con los ingredientes que escribió el usuario (ej: ["arroz", " Tomate "]).
# Devuelve como máximo las 5 mejores recetas: primero las que menos ingredientes le faltan.
# No imprime nada ni pide nada: solo devuelve datos (así se podrá reutilizar en el servidor).

def buscar_recetas(ingredientes_usuario):

    # Convertimos cada ingrediente del usuario en su conjunto de palabras (una sola vez, antes del bucle)
    disponibles = []
    for texto in ingredientes_usuario:
        conjunto = palabras(texto)

        # Descartamos los que se queden vacíos (ej: si escribió solo una coma), porque un conjunto vacío estaría "contenido" en cualquier ingrediente y lo encontraría todo
        if len(conjunto) > 0:
            disponibles.append(conjunto)

    # Lista donde iremos guardando los resultados
    resultados = []

    # Recorremos todas las recetas: id_receta es el identificador y nombres la lista de sus ingredientes
    for id_receta, nombres in ingredientes_por_receta.items():

        # Ingredientes de esta receta que el usuario tiene y que no tiene
        encontrados = []
        faltan = []

        # Recorremos los ingredientes de la receta
        for nombre in nombres:

            # Si el usuario lo tiene (comparando por palabras), lo apuntamos como encontrado
            if tiene_ingrediente(nombre, disponibles):
                encontrados.append(nombre)

            # Si no, lo apuntamos como faltante
            else:
                faltan.append(nombre)

        # Solo guardamos la receta si el usuario tiene al menos un ingrediente de ella
        if len(encontrados) > 0:
            resultados.append({
                "id": id_receta,
                "titulo": titulos[id_receta],
                "encontrados": encontrados,
                "faltan": faltan,
                "num_encontrados": len(encontrados),
                "num_faltan": len(faltan)
            })

    # Ordenamos: primero las que tienen MENOS faltantes; si empatan, las que tienen MÁS encontrados
    # (el signo menos delante de num_encontrados hace que ese criterio vaya de mayor a menor)
    resultados.sort(key=lambda r: (r["num_faltan"], -r["num_encontrados"]))

    # Devolvemos solo las 5 primeras
    return resultados[:5]


# ---------- 4. PROGRAMA PRINCIPAL  ----------

if __name__ == "__main__":

    # Pedimos los ingredientes al usuario (siempre llega como un único texto)
    entrada = input("Introduce los ingredientes separados por comas: ")

    # Separamos el texto por las comas y obtenemos una lista
    ingredientes_usuario = entrada.split(",")

    # Buscamos las mejores recetas
    resultados = buscar_recetas(ingredientes_usuario)

    # Si no hay ninguna, avisamos con un mensaje
    if len(resultados) == 0:
        print("No se han encontrado recetas.")

    # Si hay, las mostramos una a una
    else:
        for receta in resultados:

            # \n deja una línea en blanco antes de cada receta
            print("\n" + receta["titulo"])

            # join une los elementos de la lista en un solo texto separado por comas
            print("Tienes:", ", ".join(receta["encontrados"]))

            # Si no falta nada, lo decimos; si falta algo, lo listamos
            if len(receta["faltan"]) == 0:
                print("Te faltan: nada, ¡tienes todo!")
            else:
                print("Te faltan:", ", ".join(receta["faltan"]))