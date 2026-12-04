# Asociar cada ingrediente con los productos equivalentes de Consum
#
# Código generado con IA
#
# ingredientes(id, nombre)
# productos(id_producto, nombre, cantidad, marca, precio_eur, categoria)
# ingrediente_producto(id_ingrediente, id_producto)   <- resultado
#
# Idea: un producto es "equivalente" a un ingrediente si el nombre del producto
# empieza por el ingrediente (el "nucleo" del nombre), no si lo contiene en
# cualquier sitio. Ej.: "tomate" -> "Tomate Pera" SI; "Atun en Tomate" NO.
#
# Pasos:
#   1. Limpiar el ingrediente: quitar cantidades, preparaciones ("picado"),
#      subordinadas ("para rebozar"), alternativas ("o", "/") y sinonimos.
#   2. Buscar productos que contengan TODAS las palabras del nucleo.
#   3. Puntuar: la palabra principal tiene que estar al principio del producto
#      y el producto no debe tener muchas palabras de mas.
#   4. Descartar productos "derivados" (galleta de X, yogur de X, sabor X...).
#   5. Si no hay coincidencia completa, relajar quitando palabras del final.
#   6. Guardar: automaticas (alta), revisar (media/baja), sin producto.

import re
from collections import defaultdict

import pandas as pd

from normalizacion import (buscar_archivo, sin_tildes, limpiar_ingrediente, _nucleo,
                           tokens_producto, SOFT, PREFIJOS, DERIVADOS,
                           DERIVADOS_ANYWHERE, FORMATO, STOP)

# --------------------------------------------------
# Parametros ajustables
# --------------------------------------------------
RUTA_INGREDIENTES = "ingredientes.csv"
RUTA_PRODUCTOS = "productos.csv"
RUTA_RECETA_INGREDIENTE = "receta_ingrediente.csv"   # opcional (solo para priorizar)

MAX_PRODUCTOS_POR_INGREDIENTE = 12   # tope de productos por ingrediente
UMBRAL_AUTOMATICO = 0.55             # score minimo para guardar sin revisar
UMBRAL_REVISION = 0.25               # score minimo para aparecer en revision
INCLUIR_MEDIA_EN_TABLA = False       # True: la tabla final incluye tambien las "media"


# --------------------------------------------------
# 2. Cargar datos
# --------------------------------------------------
RUTA_INGREDIENTES = buscar_archivo(RUTA_INGREDIENTES)
RUTA_PRODUCTOS = buscar_archivo(RUTA_PRODUCTOS)
print("Leyendo:", RUTA_INGREDIENTES, "y", RUTA_PRODUCTOS)
ingredientes = pd.read_csv(RUTA_INGREDIENTES, encoding="utf-8-sig")
productos = pd.read_csv(RUTA_PRODUCTOS, encoding="utf-8-sig")

if not {"id", "nombre"}.issubset(ingredientes.columns):
    raise ValueError("ingredientes.csv necesita las columnas id, nombre")
if not {"id_producto", "nombre"}.issubset(productos.columns):
    raise ValueError("productos necesita las columnas id_producto, nombre")

ingredientes = ingredientes.dropna(subset=["nombre"]).copy()
productos = productos.dropna(subset=["nombre"]).copy()

productos["tokens"] = productos["nombre"].apply(tokens_producto)
# palabras "de contenido": sin envase/formato (para medir cuanto sobra en el nombre)
productos["contenido"] = productos["tokens"].apply(
    lambda ts: [w for w in ts if w not in FORMATO and w not in STOP]
)
ingredientes["nucleo"] = ingredientes["nombre"].apply(limpiar_ingrediente)

# indice invertido palabra -> posiciones en productos
indice = defaultdict(set)
for pos, toks in enumerate(productos["tokens"]):
    for w in set(toks):
        indice[w].add(pos)

tokens_prod = productos["tokens"].tolist()
contenido_prod = productos["contenido"].tolist()
ids_prod = productos["id_producto"].tolist()
nombres_prod = productos["nombre"].tolist()


# --------------------------------------------------
# 3. Puntuacion
# --------------------------------------------------
def puntuar(nucleo, pos, factor):
    """Score 0-1 de un producto para un nucleo de ingrediente, o None si se descarta."""
    toks = tokens_prod[pos]
    cont = contenido_prod[pos] or toks
    if not cont:
        return None

    # descartar derivados
    for w0 in {toks[0], cont[0]}:
        if w0 in DERIVADOS and w0 not in nucleo:
            return None
    if any(w in DERIVADOS_ANYWHERE and w not in nucleo for w in toks):
        return None

    # posicion de la palabra principal del ingrediente en el producto
    posiciones = [cont.index(w) for w in nucleo if w in cont]
    if not posiciones:
        return None
    primera = min(posiciones)
    # los prefijos (lomo, filete, queso...) no cuentan como otro alimento
    previas = [w for w in cont[:primera] if w not in PREFIJOS]
    bonus_pos = {0: 1.0, 1: 0.4}.get(len(previas), 0.1)

    # cuanta parte del nombre del producto explica el ingrediente
    cobertura = len(set(nucleo) & set(cont)) / len(set(cont))

    score = (0.55 * bonus_pos + 0.45 * cobertura) * factor
    return round(score, 3)


def candidatos(nucleo):
    conjuntos = [indice.get(w, set()) for w in nucleo]
    if not conjuntos or any(len(c) == 0 for c in conjuntos):
        return set()
    return set.intersection(*conjuntos)


# --------------------------------------------------
# 4. Asociar
# --------------------------------------------------
filas = []   # (id_ing, ing, id_prod, prod, score, tipo)


def variantes(nucleo):
    """Genera (subnucleo, factor, tipo) de mas a menos estricto."""
    n = len(nucleo)
    yield nucleo, 1.0, "completa"
    sin_blandas = [w for w in nucleo if w not in SOFT] or nucleo[:1]
    if sin_blandas != nucleo:
        yield sin_blandas, 0.9, "completa"
    # quitar palabras del final conservando la primera (palabra principal)
    for k in range(n - 1, 0, -1):
        if nucleo[:k] != sin_blandas:
            yield nucleo[:k], 0.6 * k / n, "parcial"


def buscar(nucleo, factor_extra=1.0, forzar_parcial=False):
    encontrados = {}
    for sub, factor, tipo in variantes(nucleo):
        if forzar_parcial:
            tipo = "parcial"
        for pos in candidatos(sub):
            s_ = puntuar(sub, pos, factor * factor_extra)
            if s_ is not None and s_ > encontrados.get(pos, (0,))[0]:
                encontrados[pos] = (s_, tipo)
        if any(t == "completa" for _, t in encontrados.values()):
            break
    return encontrados


for id_ing, nombre, nucleo in zip(ingredientes["id"], ingredientes["nombre"], ingredientes["nucleo"]):
    if not nucleo:
        continue

    encontrados = buscar(nucleo)

    # ingredientes compuestos ("sal y pimienta"): buscar cada parte por separado
    if not any(t == "completa" for _, t in encontrados.values()):
        txt = re.sub(r"\(.*?\)", " ", sin_tildes(nombre))
        if re.search(r"\sy\s", txt):
            for parte in re.split(r"\sy\s", txt):
                nuc = _nucleo(parte)
                if nuc:
                    for pos, v in buscar(nuc, 0.9, forzar_parcial=True).items():
                        if v[0] > encontrados.get(pos, (0,))[0]:
                            encontrados[pos] = v

    if not encontrados:
        continue

    # a igualdad de score, nombres mas cortos primero (mas "genericos")
    mejores = sorted(encontrados.items(),
                     key=lambda x: (-x[1][0], len(contenido_prod[x[0]]), nombres_prod[x[0]]))
    mejor = mejores[0][1][0]
    for pos, (s_, tipo) in mejores[:MAX_PRODUCTOS_POR_INGREDIENTE]:
        if s_ < 0.6 * mejor:     # descartar los claramente peores que el mejor
            continue
        filas.append((id_ing, nombre, ids_prod[pos], nombres_prod[pos], s_, tipo))

todas = pd.DataFrame(filas, columns=["id_ingrediente", "ingrediente", "id_producto",
                                     "producto", "score", "tipo"])


def confianza(fila):
    if fila["tipo"] == "completa" and fila["score"] >= UMBRAL_AUTOMATICO:
        return "alta"
    if fila["score"] >= UMBRAL_REVISION:
        return "media"
    return "baja"


todas["confianza"] = todas.apply(confianza, axis=1)

# --------------------------------------------------
# 5. Tablas de salida
# --------------------------------------------------
niveles_tabla = {"alta", "media"} if INCLUIR_MEDIA_EN_TABLA else {"alta"}
ingrediente_producto = (
    todas[todas["confianza"].isin(niveles_tabla)][["id_ingrediente", "id_producto"]]
    .drop_duplicates()
    .sort_values(["id_ingrediente", "id_producto"])
)

# --------------------------------------------------
# 5b. Decisiones manuales (se aplican siempre sobre el resultado automatico)
# --------------------------------------------------
# a) coincidencias_revisadas.csv: copia de coincidencias_revisar.csv donde has
#    puesto aceptar = 1 en las filas buenas (se anaden a la tabla).
# b) decisiones_manuales.csv: columnas id_ingrediente, id_producto, accion
#    (anadir / quitar). Sirve sobre todo para quitar asociaciones automaticas malas.
# Ninguno de los dos se sobrescribe al volver a ejecutar el script.
ids_ing_validos = set(ingredientes["id"])
ids_prod_validos = set(productos["id_producto"])
anadir, quitar = [], []

ruta_rev = buscar_archivo("coincidencias_revisadas.csv", obligatorio=False)
if ruta_rev:
    rev = pd.read_csv(ruta_rev, encoding="utf-8-sig")
    marcadas = rev[pd.to_numeric(rev["aceptar"], errors="coerce") == 1]
    anadir += list(zip(marcadas["id_ingrediente"], marcadas["id_producto"]))

ruta_dec = buscar_archivo("decisiones_manuales.csv", obligatorio=False)
if ruta_dec:
    dec = pd.read_csv(ruta_dec, encoding="utf-8-sig")
    dec["accion"] = dec["accion"].astype(str).str.strip().str.lower()
    anadir += list(zip(dec.loc[dec["accion"].isin(["anadir", "añadir"]), "id_ingrediente"],
                       dec.loc[dec["accion"].isin(["anadir", "añadir"]), "id_producto"]))
    quitar += list(zip(dec.loc[dec["accion"] == "quitar", "id_ingrediente"],
                       dec.loc[dec["accion"] == "quitar", "id_producto"]))

anadir = [(i, p) for i, p in anadir if i in ids_ing_validos and p in ids_prod_validos]
n_auto = len(ingrediente_producto)
if anadir:
    ingrediente_producto = pd.concat(
        [ingrediente_producto, pd.DataFrame(anadir, columns=["id_ingrediente", "id_producto"])])
if quitar:
    pares_quitar = set(quitar)
    ingrediente_producto = ingrediente_producto[
        [(i, p) not in pares_quitar for i, p in zip(ingrediente_producto["id_ingrediente"],
                                                    ingrediente_producto["id_producto"])]]
ingrediente_producto = (ingrediente_producto.drop_duplicates()
                        .sort_values(["id_ingrediente", "id_producto"]))
print(f"Decisiones manuales: +{len(anadir)} anadidas, -{len(quitar)} quitadas "
      f"({n_auto} automaticas -> {len(ingrediente_producto)} finales)")

# Para revisar: ingredientes SIN ninguna asociacion automatica
ya = set(ingrediente_producto["id_ingrediente"])
revision = todas[~todas["id_ingrediente"].isin(ya) & (todas["confianza"] != "baja")].copy()
revision = revision.sort_values(["id_ingrediente", "score"], ascending=[True, False])
revision["aceptar"] = ""   # rellena con 1 las filas correctas

# Prioridad: en cuantas recetas aparece cada ingrediente
ruta_ri = buscar_archivo(RUTA_RECETA_INGREDIENTE, obligatorio=False)
if ruta_ri:
    ri = pd.read_csv(ruta_ri, encoding="utf-8-sig")
    uso = ri.groupby("id_ingrediente")["id_receta"].nunique().rename("n_recetas")
else:
    uso = pd.Series(dtype=int, name="n_recetas")

sin_producto = ingredientes[~ingredientes["id"].isin(ya)][["id", "nombre", "nucleo"]].copy()
sin_producto.columns = ["id_ingrediente", "nombre", "nucleo"]
sin_producto["nucleo"] = sin_producto["nucleo"].apply(" ".join)
sin_producto["tiene_candidatos_revision"] = sin_producto["id_ingrediente"].isin(set(revision["id_ingrediente"]))
sin_producto = sin_producto.merge(uso, left_on="id_ingrediente", right_index=True, how="left")
sin_producto["n_recetas"] = sin_producto["n_recetas"].fillna(0).astype(int)
sin_producto = sin_producto.sort_values("n_recetas", ascending=False)

ingrediente_producto.to_csv("ingrediente_producto.csv", index=False, encoding="utf-8-sig")
revision.to_csv("coincidencias_revisar.csv", index=False, encoding="utf-8-sig")
sin_producto.to_csv("ingredientes_sin_producto.csv", index=False, encoding="utf-8-sig")
todas.to_csv("todas_las_coincidencias.csv", index=False, encoding="utf-8-sig")

# --------------------------------------------------
# 6. Resumen
# --------------------------------------------------
print("Ingredientes:", len(ingredientes))
print("Productos:", len(productos))
print("Asociaciones guardadas:", len(ingrediente_producto))
print("Ingredientes con producto:", ingrediente_producto["id_ingrediente"].nunique())
print("Ingredientes solo para revisar:", revision["id_ingrediente"].nunique())
print("Ingredientes sin producto:", len(sin_producto))
if len(uso):
    cubiertas = uso[uso.index.isin(ya)].sum()
    print(f"Cobertura de usos en recetas: {cubiertas / uso.sum():.1%}")
