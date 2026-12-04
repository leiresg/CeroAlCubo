import requests
from bs4 import BeautifulSoup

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

urls = obtener_urls('https://tienda.consum.es/sitemap_product_es.xml')
# Comprobamos que ha ido bien:
print(len(urls))
print(urls[:5])

# Guardamos las URL en un fichero (solo si la descarga ha funcionado)
if urls:
    with open('data/raw/urls_productos.txt', 'w', encoding='utf-8') as f:
        for url in urls:
            f.write(url + '\n')