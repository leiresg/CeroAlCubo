# consultas.py: lógica del buscador (generado a partir de consultas_integrado.ipynb).
# Es todo el cuaderno menos el programa principal (el input/print), para poder hacer
#     import consultas
# desde el servidor TCP. Hay que ejecutarlo en la carpeta de los CSV.
# Código generado con IA


# Librería para leer los CSV y trabajar con tablas
import pandas as pd

# Librería para quitar las tildes de las palabras
import unicodedata


# Recibe un texto y devuelve el mismo texto sin tildes (ej: "calabacín" -> "calabacin")
def sin_tildes(texto):

    # Separa cada letra de su tilde (la "í" pasa a ser "i" + el signo de la tilde)
    texto = unicodedata.normalize("NFD", texto)

    # Nos quedamos solo con las letras y descartamos los signos de tilde
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


# Recibe un texto (ej: "Queso Parmesano rallado") y devuelve el CONJUNTO de sus palabras ya normalizadas:
# en minúsculas, sin tildes y con el plural sencillo quitado (ej: {"queso", "parmesano", "rallado"}).
def palabras(texto):

    # Conjunto donde iremos guardando las palabras (un conjunto no repite elementos)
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


# Leemos los CSV (tienen que estar en la misma carpeta que este cuaderno)
recetas = pd.read_csv("recetas.csv", encoding = "utf-8")
ingredientes = pd.read_csv("ingredientes.csv", encoding = "utf-8")
receta_ingrediente = pd.read_csv("receta_ingrediente.csv", encoding = "utf-8")

# Enlaces de las recetas: id, enlace y fuente (las de Lecturas y Consumer Eroski aún no tienen enlace)
try:
    enlaces_csv = pd.read_csv("enlaces.csv", encoding = "utf-8")
except FileNotFoundError:
    # Si falta enlaces.csv el programa sigue funcionando, pero las recetas salen sin enlace
    enlaces_csv = pd.DataFrame({"id": [], "enlace": [], "fuente": []})
    print("No se ha encontrado enlaces.csv: las recetas se mostrarán sin enlace.")

# Los enlaces vacíos se leen como NaN; los cambiamos por texto vacío para poder comprobarlos fácilmente
enlaces_csv["enlace"] = enlaces_csv["enlace"].fillna("")
enlaces_csv["fuente"] = enlaces_csv["fuente"].fillna("")

# Ponemos los nombres de los ingredientes en minúsculas y sin espacios sobrantes
ingredientes["nombre"] = ingredientes["nombre"].str.lower().str.strip()

# Unimos las tablas para tener, en cada fila, el nombre del ingrediente en lugar de su identificador
# (la 2ª consulta, la de la compra, también usa esta tabla)
receta_ingrediente_2 = pd.merge(receta_ingrediente, ingredientes, left_on="id_ingrediente", right_on="id")

# Quitamos los ingredientes repetidos dentro de una misma receta
# (miramos solo id_receta e id_ingrediente, porque la cantidad puede ser distinta)
receta_ingrediente_2 = receta_ingrediente_2.drop_duplicates(subset=["id_receta", "id_ingrediente"])

# Agrupamos por receta: {id_receta: [nombres de sus ingredientes]}
ingredientes_por_receta = receta_ingrediente_2.groupby("id_receta")["nombre"].apply(list).to_dict()

# Diccionarios {id_receta: dato} para sacar el título, el enlace y la fuente de cada receta a partir de su id
titulos = recetas.set_index("id")["titulo"].to_dict()
enlaces = enlaces_csv.set_index("id")["enlace"].to_dict()
fuentes = enlaces_csv.set_index("id")["fuente"].to_dict()

# Diccionario {nombre del ingrediente: conjunto de sus palabras normalizadas}.
# Se calcula UNA sola vez aquí, para no repetir el trabajo en cada búsqueda
palabras_de = {}
for nombre in ingredientes["nombre"].tolist():
    palabras_de[nombre] = palabras(nombre)


# Recibe el nombre de un ingrediente de una receta y la lista de lo que tiene el usuario
# (cada elemento ya convertido en un conjunto de palabras).
# Devuelve True si el usuario tiene ese ingrediente y False si no.
def tiene_ingrediente(nombre, disponibles):

    # Recorremos cada cosa que ha escrito el usuario
    for mio in disponibles:

        # Coincide si TODAS las palabras de lo que escribió están dentro de las del ingrediente
        # (el operador <= entre conjuntos significa "está contenido en")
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

        # Descartamos los que se queden vacíos (ej: si escribió solo una coma),
        # porque un conjunto vacío estaría "contenido" en cualquier ingrediente y lo encontraría todo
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
                "id": int(id_receta),
                "titulo": titulos[id_receta],
                "enlace": enlaces.get(id_receta, ""),
                "fuente": fuentes.get(id_receta, ""),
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

# Integración: ahora usa ingrediente_producto.csv y productos_consum_limpios.csv, y se ha añadido
# el control de valores vacíos (marca, formato, precio, cantidad) y una lista de alternativas.

# Cargar tablas del supermercado. Si los archivos no están en la carpeta, el programa sigue funcionando solo con las recetas
try:
    relacion_prod_ing = pd.read_csv("ingrediente_producto.csv", encoding="utf-8-sig")
    productos_super = pd.read_csv("productos.csv", encoding="utf-8-sig")
    consum = True
except FileNotFoundError:
    consum = False
    print("No se han encontrado los CSV del supermercado: se mostrarán solo las recetas.")


# Devuelve el texto de un valor del CSV, o "" si está vacío (NaN)
def texto_o_vacio(valor):
    return "" if pd.isna(valor) else str(valor)


def calcular_compra_receta(receta_elegida):
    """
    Recibe el diccionario de la receta elegida (devuelto por buscar_recetas).
    Usa directamente receta_elegida["faltan"] para buscar cada ingrediente en el súper,
    elegir el producto asociado más barato y calcular el precio total.
    """
    id_receta = receta_elegida["id"]
    faltan_nombres = set(receta_elegida["faltan"])

    # Filtramos las filas de esta receta (usando receta_ingrediente_2 que ya creó la 1ª consulta)
    filas_receta = receta_ingrediente_2[receta_ingrediente_2["id_receta"] == id_receta]

    cesta_compra = []
    sin_producto = []
    precio_total = 0.0

    for _, fila in filas_receta.iterrows():
        nombre_ing = fila["nombre"]

        # Si el usuario YA lo tiene en casa (no está en 'faltan'), no lo compramos
        if nombre_ing not in faltan_nombres:
            continue

        id_ing = fila["id_ingrediente"]
        cantidad_receta = texto_o_vacio(fila["cantidad"])

        # Texto para los ingredientes sin producto: con su cantidad solo si la hay
        nombre_con_cantidad = f"{nombre_ing} ({cantidad_receta})" if cantidad_receta != "" else nombre_ing

        # Buscamos productos asociados a este id_ingrediente en la tabla puente
        filas_rel = relacion_prod_ing[relacion_prod_ing["id_ingrediente"] == id_ing]

        if filas_rel.empty:
            sin_producto.append(nombre_con_cantidad)
            continue

        # Buscamos esos productos en el catálogo (sin los que no tienen precio) y elegimos el MÁS BARATO
        ids_prod = filas_rel["id_producto"].tolist()
        candidatos = productos_super[productos_super["id_producto"].isin(ids_prod)]
        candidatos = candidatos.dropna(subset=["precio_eur"])

        if candidatos.empty:
            sin_producto.append(nombre_con_cantidad)
            continue

        candidatos = candidatos.sort_values(by="precio_eur", ascending=True)
        prod_barato = candidatos.iloc[0]
        precio = float(prod_barato["precio_eur"])
        precio_total += precio

        marca = texto_o_vacio(prod_barato.get("marca", ""))
        formato = f"{texto_o_vacio(prod_barato.get('cantidad', ''))} {texto_o_vacio(prod_barato.get('unidad', ''))}".strip()

        # Las 3 siguientes opciones más baratas, por si el usuario prefiere otra
        alternativas = []
        for _, alt in candidatos.iloc[1:4].iterrows():
            alternativas.append({
                "producto": alt["nombre"],
                "marca": texto_o_vacio(alt.get("marca", "")),
                "precio_eur": float(alt["precio_eur"])
            })

        cesta_compra.append({
            "ingrediente": nombre_ing,
            "cantidad_receta": cantidad_receta,
            "producto": prod_barato["nombre"],
            "marca": marca if marca != "" else "Sin marca",
            "formato": formato,
            "precio_eur": precio,
            "alternativas": alternativas
        })

    return cesta_compra, round(precio_total, 2), sin_producto


# Recibe el diccionario de la receta elegida (devuelto por buscar_recetas) y devuelve su información completa:
# título, enlace, fuente, TODOS sus ingredientes con la cantidad que pide la receta, y lo que tienes / te falta.
def info_receta(receta_elegida):

    id_receta = receta_elegida["id"]

    # Filas de esta receta (receta_ingrediente_2 ya trae el nombre del ingrediente y su cantidad)
    filas_receta = receta_ingrediente_2[receta_ingrediente_2["id_receta"] == id_receta]

    ingredientes_receta = []
    for _, fila in filas_receta.iterrows():
        ingredientes_receta.append({
            "nombre": fila["nombre"],
            "cantidad": "" if pd.isna(fila["cantidad"]) else str(fila["cantidad"])
        })

    return {
        "id": int(id_receta),
        "titulo": receta_elegida["titulo"],
        "enlace": receta_elegida.get("enlace", ""),
        "fuente": receta_elegida.get("fuente", ""),
        "ingredientes": ingredientes_receta,
        "encontrados": receta_elegida["encontrados"],
        "faltan": receta_elegida["faltan"]
    }


# Construye el diccionario de una receta a partir de su id y de los ingredientes del usuario.
# Devuelve lo mismo que un elemento de buscar_recetas, o None si la receta no existe.
# (La usará el servidor TCP, que recibe solo el id de la receta y los ingredientes.)
def receta_por_id(id_receta, ingredientes_usuario):

    if id_receta not in ingredientes_por_receta:
        return None

    disponibles = []
    for texto in ingredientes_usuario:
        conjunto = palabras(texto)
        if len(conjunto) > 0:
            disponibles.append(conjunto)

    encontrados = []
    faltan = []
    for nombre in ingredientes_por_receta[id_receta]:
        if tiene_ingrediente(nombre, disponibles):
            encontrados.append(nombre)
        else:
            faltan.append(nombre)

    return {
        "id": int(id_receta),
        "titulo": titulos[id_receta],
        "enlace": enlaces.get(id_receta, ""),
        "fuente": fuentes.get(id_receta, ""),
        "encontrados": encontrados,
        "faltan": faltan,
        "num_encontrados": len(encontrados),
        "num_faltan": len(faltan)
    }
