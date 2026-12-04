from selenium import webdriver
from selenium.webdriver.common.by import By
import time

f_cat = open("data/raw/categorias_seleccionadas.txt", "r", encoding="utf-8")
urls_cat = []
for url in f_cat.read().split():
    urls_cat.append(url)
f_cat.close()

driver = webdriver.Chrome()
driver.get(urls_cat[0]+"?orderById=5&page=1&showProducts=true")
time.sleep(5)

# cerramos el aviso de cookies
driver.find_element(By.ID, "onetrust-accept-btn-handler").click()
time.sleep(2)

# creamos un fichero para guardar la información de los productos
f_prod = open("data/raw/productos_consum.csv", "w", encoding="utf-8")
f_prod.write("nombre;marca;precio;categoria\n")

total = 0

for url in urls_cat:
    # seleccionamos el elemento de la url correspondiente al nombre de la categoría
    categoria = url.split("/")[5]

    # cargamos la primera página de la categoría
    driver.get(url + "?orderById=5&page=1&showProducts=true")
    time.sleep(5)
    urls_visitadas = []

    while True:

        # url de la página en la que estamos
        url_actual = driver.current_url

        if url_actual in urls_visitadas:
            print("Página repetida. Fin.")
            break

        urls_visitadas.append(url_actual)

        # esperamos a que las tarjetas estén rellenas antes de guardar nada
        for intento in range(8):
            filas = []
            sin_nombre = 0
            tarjetas = driver.find_elements(By.CLASS_NAME, "widget-product")

            # buscamos dentro de cada producto, ya que no todos tienen los mismos atributos
            for t in tarjetas:
                try:
                    nombre = t.find_element(By.TAG_NAME, "h3").get_attribute("textContent").strip()
                except:
                    nombre = ""

                # algunos productos no tienen marca
                try:
                    marca = t.find_element(By.CLASS_NAME, "brand-link").get_attribute("textContent").strip()
                except:
                    marca = ""

                try:
                    precio = t.find_element(By.CLASS_NAME, "product-info-price__price").get_attribute("textContent").strip()
                except:
                    precio = ""

                # todos los productos tienen nombre: si falta, la tarjeta aún no ha cargado
                if nombre == "":
                    sin_nombre = sin_nombre + 1
                else:
                    filas.append(nombre + ";" + marca + ";" + precio + ";" + categoria + "\n")

            if len(tarjetas) > 0 and sin_nombre == 0:
                break

            # si tras 4 intentos sigue sin cargar, recargamos la página
            if intento == 3:
                driver.get(url_actual)
                time.sleep(5)
            time.sleep(5)

        print(len(tarjetas), "sin nombre:", sin_nombre, categoria)

        for fila in filas:
            f_prod.write(fila)
            total = total + 1
        f_prod.flush()

        # pasamos a la página siguiente
        try:
            url_siguiente = driver.find_element(By.CLASS_NAME, "next-page").get_attribute("href")

            if url_siguiente in urls_visitadas:
                print("No hay más páginas.")
                break

            driver.get(url_siguiente)
            time.sleep(5)

        except:
            print("Fin.")
            break

f_prod.close()

print("total:", total)

driver.quit()