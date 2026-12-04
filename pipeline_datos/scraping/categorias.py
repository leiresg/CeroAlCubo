import requests
from bs4 import BeautifulSoup

# Reutilizamos la función obtener_urls de urls.py 
def obtener_urls(url_sitemap):
    try:
        # Descargamos el sitemap
        sitemap = requests.get(url_sitemap, headers={'User-Agent':'Mozilla/5.0'}, timeout=10)
        sitemap.raise_for_status() # lanza excepción si el código es 4xx o 5xx

        # Convertimos el sitemap (XML) en "sopa" para poder buscar etiquetas
        soup = BeautifulSoup(sitemap.text, 'lxml')

        # Encontramos las etiquetas <loc> y sacamos el texto (las URL de producto)
        locs = soup.find_all('loc')
        lista_urls = []
        for loc in locs:
            lista_urls.append(loc.get_text().strip())
        return lista_urls

    # Si la descarga falla, muestra el error y devuelve una lista vacía
    except requests.exceptions.RequestException as e:
        print(f'Error al descargar {url_sitemap}: {e}')
        return []

# Llamamos a la función obtener_urls pero esta vez con el sitemap de categorías y no las guardamos 
urls = obtener_urls('https://tienda.consum.es/sitemap_category_es.xml')
print(len(urls))
# print(urls[:5])



# Observamos las categorías principales para saber cuales debemos descartar
# print(urls[10].split('/')) -> observamos que 'despensa' es el trozo [5]
def dif_categorias(urls):
    categorias = []
    for url in urls:
        partes = url.split('/')
        categorias.append(partes[5])
    categorias = sorted(set(categorias))
    return categorias
resultado = dif_categorias(urls)
print(resultado)

# Revisamos duplicados y finalmente seleccionamos las siguientes categorías:
# [despensa, bebidas, frescos, horno, congelados-helados]

# Nos quedamos con la URL de cada categoría que hemos seleccionado (7 partes al separar por "/")
cat = ['despensa', 'bebidas', 'frescos', 'horno', 'congelados']
f = open("data/raw/categorias_seleccionadas.txt", "w", encoding="utf-8")
for url in urls:
    partes = url.split('/')
    if len(partes) == 7 and partes[5] in cat:
        print(url)
        f.write(url + "\n")
f.close()

