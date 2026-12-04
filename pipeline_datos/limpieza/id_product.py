# Poner id a los productos

import pandas as pd

productos = pd.read_csv("servidor/productos.csv")

if "id_producto" not in productos.columns:
    productos.insert(0, "id_producto", range(1, len(productos) + 1))

productos.to_csv("servidor/productos.csv", index=False, encoding="utf-8-sig")
print("Columnas:", productos.columns.tolist())
print("Total productos:", len(productos))