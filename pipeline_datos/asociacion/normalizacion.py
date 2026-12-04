# Normalizacion de nombres de ingredientes y productos.
# Lo usa asociar_ingredientes_productos.py para cruzar ingredientes y productos de Consum.
#
# Código generado IA + modificaciones hechas a mano en ek diccionario PALABRAS

import re
import unicodedata
from pathlib import Path


def buscar_archivo(nombre, obligatorio=True):
    """Busca el archivo junto al script, en la carpeta actual y en las carpetas
    superiores (incluyendo subcarpetas), para no depender de donde se ejecute."""
    base = Path(__file__).resolve().parent
    for carpeta in [base, Path.cwd(), *base.parents[:3]]:
        directo = carpeta / nombre
        if directo.exists():
            return directo
        encontrados = sorted(carpeta.rglob(nombre))
        if encontrados:
            return encontrados[0]
    if obligatorio:
        raise FileNotFoundError(f"No encuentro {nombre}. Ponlo junto al script o en la carpeta del proyecto.")
    return None



# --------------------------------------------------
# 1. Normalizacion
# --------------------------------------------------
def sin_tildes(texto):
    texto = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def singular(palabra):
    """Singular aproximado. Se aplica igual a ingredientes y productos,
    asi que solo necesita ser consistente."""
    if len(palabra) <= 3:
        return palabra
    if palabra.endswith("ces"):
        return palabra[:-3] + "z"
    if palabra.endswith("ies"):                       # ajies -> aji
        return palabra[:-2]
    if palabra.endswith(("ones", "ines", "ores", "ares", "eres", "ales", "ures")):
        return palabra[:-2]                          # limones, calabacines, colores
    if palabra.endswith("s") and not palabra.endswith("is"):
        return palabra[:-1]                          # tomates, chiles, ajos
    return palabra


STOP = set("""de del la las el los en con sin para y o u a al un una unos unas por
que se lo es su sus tipo como mas muy""".split())

# Palabras de cantidad / preparacion / ruido que no identifican al producto
RUIDO_ING = set("""
picado picada picados picadas picadito picaditos troceado troceada cortado cortada
cortados cortadas rallado rallada pelado pelada peladas lavado lavada lavados
escurrido escurrida escurridas desmenuzado desmenuzada desmigado desmigada
cocido cocida cocidos cocidas hervido hervida sancochado sancochada cocinado
cocinada asado asada limpio limpia limpios limpias desinfectado desinfectada
desinfectadas grande grandes mediano mediana
medianos medianas pequeno pequena pequenos pequenas chico chica tierno tierna
tiernos tiernas maduro madura entero entera enteros enteras trozo trozos rodaja
rodajas cubo cubos cuadrito cuadritos lamina laminas juliana julianas tira tiras
taco tacos taquito taquitos dado dados pluma plumas gajo gajos fino fina finos
finas gordo gorda gordito suficiente suficientes necesario necesaria opcional
aproximadamente aprox cantidad diente dientes hoja hojas rama ramas ramita
ramitas pizca pizcas chorro chorrito puno manojo manojito paquete paquetes lata
latas bote botes kilo kilos kg gramo gramos gr g litro litros l ml cl taza tazas
vaso vasos cucharada cucharadas cucharadita cucharaditas cda cdta cucharon
sopera soperas postre uno dos tres cuatro cinco seis media medio mitad cada
unidad unidades reserva extra_ bien poco poca mucho unos algo adicional
previamente remojado remojada remojados remojadas desvenado desvenados desvenada
sazonar adornar decorar trozada trozado deshuesado deshuesada deshuesadas
despinada despinado desalado desalada machacado machacada triturado triturada
molido_ pasado pasada licuado licuada licuados disuelta disuelto derretido
derretida templado templada tibio tibia frio fria caliente caliente hirviendo
temperatura ambiente natural_ refrigerada refrigerado congeladas_ ya
dia anterior noche toda entero
""".split())

# Sinonimos por frase (se aplican sobre texto sin tildes). Lado derecho = termino
# tal y como aparece en el catalogo de Consum.
FRASES = [
    (r"\bcrema de leche\b", "nata"),
    (r"\bcrema para (batir|montar)\b", "nata"),
    (r"\bcrema batida\b", "nata"),
    (r"\bnata liquida\b", "nata"),
    (r"\bfecula de maiz\b", "maicena"),
    (r"\balmidon de maiz\b", "maicena"),
    (r"\bmaizena\b", "maicena"),
    (r"\bazuca glas\b", "azucar glas"),
    (r"\bazucar (flor|en polvo)\b", "azucar glas"),
    (r"\bazucar (blanca|blanco|comun|granulada|granulado|extra)\b", "azucar"),
    (r"\bazucar mascabado\b", "azucar moreno"),
    (r"\bharina de trigo( comun)?\b", "harina trigo"),
    (r"\bharina (comun|de reposteria|floja|especial)\b", "harina trigo"),
    (r"\bharina de fuerza\b", "harina fuerza"),
    (r"\bpimenton dulce\b", "pimenton"),
    (r"\bpimiento morron\b", "pimiento"),
    (r"\bchile morron\b", "pimiento"),
    (r"\bcebolla (blanca|comun|francesa|dulce)\b", "cebolla"),
    (r"\bcebolla (morada|roja)\b", "cebolla morada"),
    (r"\bcebolla tierna\b", "cebolleta"),
    (r"\bcebolla china\b", "cebolleta"),
    (r"\bajo porro\b", "puerro"),
    (r"\bcarne (picada|molida)( de)? (ternera|res|vacuno)\b", "carne picada ternera"),
    (r"\bcarne (picada|molida)( de)? cerdo\b", "carne picada cerdo"),
    (r"\bcarne (picada|molida)\b", "carne picada"),
    (r"\bcarne de (res|vacuno|vacuna)\b", "ternera"),
    (r"\bcarne de (ternera)\b", "ternera"),
    (r"\bcarne de cerdo\b", "cerdo"),
    (r"\bcarne de pollo\b", "pollo"),
    (r"\bcarne de cordero\b", "cordero"),
    (r"\bcarne de pavo\b", "pavo"),
    (r"\bcaldo de (res|vacuno|carne)\b", "caldo carne"),
    (r"\bcaldo de (gallina|ave)\b", "caldo pollo"),
    (r"\bcaldo de (verdura|verduras|vegetales|vegetal)\b", "caldo verdura"),
    (r"\bcaldo vegetal\b", "caldo verdura"),
    (r"\bconsome\b", "caldo"),
    (r"\bfondo de\b", "caldo"),
    (r"\bjugo de limon\b", "zumo limon"),
    (r"\bjugo de naranja\b", "zumo naranja"),
    (r"\bjugo de pina\b", "zumo pina"),
    (r"\bjugo\b", "zumo"),
    (r"\bleche (de vaca|liquida|entera|integral|animal)\b", "leche entera"),
    (r"\bleche (descremada|desnatada|semi ?descremada|semi ?desnatada)\b", "leche desnatada"),
    (r"\bleche de soya\b", "leche soja"),
    (r"\bbebida vegetal\b", "bebida"),
    (r"\bqueso (rallado )?(mozzarella|muzzarella|muzarella)\b", "queso mozzarella"),
    (r"\b(mozzarella|muzzarella|muzarella)\b", "mozzarella"),
    (r"\bjamon (york|cocido|dulce|ingles)\b", "jamon cocido"),
    (r"\bjamon (curado|crudo|serrano|seco)\b", "jamon curado"),
    (r"\bbacon\b|\bbeicon\b|\btocino\b|\btocineta\b", "bacon"),
    (r"\bcamaron(es)?\b", "gamba"),
    (r"\bacondicionador\b", "acondicionador"),
]

# Sinonimos por palabra (ya en singular y sin tildes)
PALABRAS = {
    "jitomate": "tomate", "papa": "patata", "choclo": "maiz", "elote": "maiz",
    "durazno": "melocoton", "frutilla": "fresa", "fresone": "fresa",
    "palta": "aguacate", "betabel": "remolacha", "betarraga": "remolacha",
    "beterraga": "remolacha", "ajonjoli": "sesamo", "mani": "cacahuete",
    "zapallo": "calabaza", "ahuyama": "calabaza", "auyama": "calabaza",
    "arveja": "guisante", "alverja": "guisante", "chicharo": "guisante",
    "ejote": "judia", "habichuela": "judia", "frijol": "judia",
    "frejol": "judia", "caraota": "judia", "poroto": "judia",
    "cilatro": "cilantro", "lehuga": "lechuga", "lechuca": "lechuga",
    "culantro": "cilantro", "aji": "guindilla", "chile": "guindilla",
    "cayena": "guindilla", "chili": "guindilla", "guineo": "platano",
    "banana": "platano", "banano": "platano", "kion": "jengibre",
    "jenigre": "jengibre", "cacahuate": "cacahuete", "maicena": "maicena",
    "limon": "limon", "champignone": "champinon", "champignnone": "champinon",
    "champignon": "champinon", "hongo": "champinon", "seta": "seta",
    "res": "ternera", "vacuno": "ternera", "vacuna": "ternera",
    "chancho": "cerdo", "puerco": "cerdo", "marrano": "cerdo",
    "cacahuet": "cacahuete", "nuez": "nuez", "cerveza": "cerveza",
    "pina": "pina", "vainilla": "vainilla", "esenica": "esencia",
    "azucar": "azucar", "gaseosa": "refresco", "ketchup": "ketchup",
    "catsup": "ketchup", "kechup": "ketchup", "mayonesa": "mayonesa",
    "tallarine": "tallarin", "espaguetis": "espagueti", "espagueti": "espagueti",
    "fetuccini": "fettuccine", "fideo": "pasta", "macarron": "macarron",
    "mantequilla": "mantequilla", "manteca": "mantequilla",
    "cordero": "cordero", "pavo": "pavo", "gamba": "gamba",
    "langostino": "langostino", "pulpo": "pulpo", "calamar": "calamar",
    "chipiron": "calamar", "choco": "sepia", "jibia": "sepia",
    "merluza": "merluza", "bacalao": "bacalao", "salmon": "salmon",
    "atun": "atun", "limonero": "limon", "cebollin": "cebollino",
    "ciboulette": "cebollino", "mejillone": "mejillon", "choro": "mejillon",
    "chorito": "mejillon", "almedra": "almendra", "alberjone": "guisante",
    "arevejas": "guisante", "arvejas": "guisante", "verdura": "verdura",
    "oregano": "oregano", "esparrago": "esparrago", "poro": "puerro", "sal y pimienta": "sal",
    "esencia de vainilla": "vainilla de madagascar", "maicena": "harina de maiz", "queso parmesano": "queso grana padano",
    "paprika": "pimenton dulce", "polvo de hornear": "levadura", "aji panca": "pimiento picante",
    "sillao": "salsa soja", "avena": "copos de avena", "bicarbonato de sodio": "bicarbonato",
    "ricota": "ricotta", "pure de tomate": "passata de tomate", "morron": "pimiento morron",
    "morron rojo": "pimiento morron", "aji color": "guindilla picante", 
    "leche de coco": "jugo de coco", "chile chipotle": "guindilla picante",
    "leche de soja": "bebida de soja", "espaguetis": "spaghetti", "extracto de tomate": "tomate doble concentrado", 
    "vainilla": "vainilla de madagascar", "huevo duro": "huevo", "rabanos": "rabanito", "calabacitas": "calabaza", 
    "zucchini": "calabacin", "levadura quimica": "levadura", "capote": "boniato", "sal de mar": "sal", 
    "sal de grano": "sal", "brotes de soja": "brotes germinados",
    "coñac": "brandy", "carne molida de res": "preparado picada de vacuno",
    "huevo batido": "huevo", "salsa catsup": "ketchup", "cebolla larga": "cebolla tierna",
    "palitos de cangrejo": "baritas de surimi", "elote desgranado": "maiz dulce",
    "pipas de girasol": "pipas", "matambre": "panceta", "ricota magra": "ricota",
    "panko": "pan rallado estilo japones", "uvas pasas": "pasas", "papa amarilla": "patata", "albahaca deshidratada": "albahaca", "chicharron prensado": "panceta", 
    "lomos de bacalao": "bacalao", "manzanas rojas": "manzana roja", "pasta de espagueti": "spaghetti",
    "guisantes congelados": "guisantes finos", "pan duro": "pan", "vino negro": "vino tinto",
    "cerveza oscura": "cerveza tostada", "guindilla roja": "pimenton picante",
    "tofu en bloque": "tofu bio", "galleta oreo": "oreo", "azafran de pelo": "azafran",
    "atun en conserva": "atun claro", "semillas de calabaza": "pipas calabaza", "setas de temporada": "setas", "fideo cabello de angel": "cabello de angel",
    "fecula de tapioca": "tapioca", "espirales de colores": "espirales con vegetales", "fideos tornillo": "espirales", 
}

# Palabras "blandas": si el ingrediente no encuentra producto con ellas, se prueba sin ellas
SOFT = set("""fresco fresca seco seca polvo crudo cruda extra suave normal comun casero tradicional
natural blanco blanca neutro vegetal recien fino fina grueso gruesa mar
rojo verde amarillo""".split())

# Palabras delante del nombre real que no cuentan como "otro alimento"
PREFIJOS = set("""lomo lomos filete filetes pechuga pechugas muslo muslos contramuslo contramuslos
alita alitas ala alas trozo trozos rodaja rodajas loncha lonchas medallon medallones
solomillo costilla costillas chuleta chuletas carrillera carrilleras porcion porciones
queso molinillo pieza mini baby gran bio ecologico ecologica fresco fresca fino fina""".split())

# Si el producto empieza por una de estas palabras y el ingrediente no la
# menciona, es un producto derivado (no sirve como ingrediente "a secas").
DERIVADOS = set("""
galleta galletas barrita barritas bombon bombones helado helados yogur yogures
batido batidos bebida refresco snack snacks turron turrones tarta tartas pizza
pizzas croqueta croquetas bizcocho bizcochos caramelo caramelos chicle chicles
chuche chucherias gominola gominolas cereales cereal granola barquillo mousse
flan natilla natillas postre postres sorbete tarrina polo polos magdalena
magdalenas palmera palmeras donut donuts croissant croissants napolitana
bocadito bocaditos empanada empanadilla hamburguesa burger albondigas albondiga
nuggets nugget sandwich sandwiches bocadillo pastel pasteles roscon tortita
tortitas crackers cracker aperitivo aperitivos gnocchi gnocchis lasana canelones
ravioli raviolis tortellini tortellinis yatekomo sopa pure puré smoothie
whey proteina protein suplemento capsulas capsula cafe_ infusion mini
champu gel jabon acondicionador desodorante detergente suavizante
""".split())

# Palabras que, en cualquier posicion, delatan un derivado ("sabor a", "relleno de"...)
DERIVADOS_ANYWHERE = {"sabor", "sabores", "relleno", "rellena", "rellenos", "rellenas",
                      "aroma", "tipo", "estilo", "granizado", "merengada", "sorpresa",
                      "kinder", "caramelizada", "glaseada", "light_"}

# Palabras de formato/envase que no cuentan al comparar longitud del producto
FORMATO = set("""pack unidades unidad ud uds bolsa bolsas bolsita bolsitas botella botellas
bote frasco brik lata latas caja paquete bandeja tarro tarrina sobre sobres garrafa
granel pieza piezas pet malla lonchas loncha mini surtido origen espana certificado
certific gran ecologico ecologica bio marca d o p dop igp i g p 0 100 1 2 3 4 5 6 8 12 20
cristal natural_ pasteurizada""".split())


# ------------------------------------------------------------------
# Frases, limpieza de ingredientes y tokens de producto
# Las claves de PALABRAS con varias palabras (ej: "polvo para hornear")
# pasan a ser frases (FRASES) para que se apliquen antes de separar en palabras.
# ------------------------------------------------------------------
# Las claves con varias palabras ("polvo para hornear") pasan a ser frases
for _k in [k for k in PALABRAS if " " in k]:
    FRASES.append((r"\b" + re.escape(_k) + r"\b", PALABRAS.pop(_k)))


def _aplicar_frases(texto):
    for patron, reemplazo in FRASES:
        texto = re.sub(patron, reemplazo, texto)
    return texto


def _traducir(w):
    """Aplica PALABRAS; si el valor tiene varias palabras, las separa en palabras sueltas."""
    return [singular(x) for x in PALABRAS.get(w, w).split() if x not in STOP]


def limpiar_ingrediente(nombre):
    """Devuelve la lista de palabras 'nucleo' (canonicas) de un ingrediente."""
    t = sin_tildes(nombre)
    t = re.sub(r"\(.*?\)|\(.*$", " ", t)
    t = _aplicar_frases(t)     # antes de cortar por "para", "o", "/"...
    partes = re.split(r"\s/\s?|/|,|:|;|\+|\s+o\s+|\s+u\s+|\s+para\s+|\s+que\s+|\s+hasta\s+| - ", t)
    for parte in partes:
        nucleo = _nucleo(parte)
        if nucleo:
            return nucleo
    return []


def _nucleo(texto):
    texto = _aplicar_frases(texto)
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    palabras = []
    for w in texto.split():
        if w in STOP or re.match(r"^\d", w):
            continue
        w = singular(w)
        if w in RUIDO_ING:
            continue
        for x in _traducir(w):
            if x not in palabras:
                palabras.append(x)
    return palabras


def tokens_producto(nombre):
    """Lista ordenada de palabras canonicas del producto (sin stopwords)."""
    t = _aplicar_frases(sin_tildes(nombre))
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    palabras = []
    for w in t.split():
        if w in STOP or re.match(r"^\d", w):
            continue
        palabras.extend(_traducir(singular(w)))
    return palabras

