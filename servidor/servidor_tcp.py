# Servidor TCP de CeroAlCubo (buscador de recetas y compra)
# Formatos esperados:
#   BUSCAR;ing1,ing2,...
#   COMPRAR;id_receta;ing1,ing2,...

from socket import *
import json
import consultas


def separar_ingredientes(texto):
    lista = []
    for ingrediente in texto.split(','):
        ingrediente = ingrediente.strip()
        if ingrediente != '':
            lista.append(ingrediente)
    return lista


socket_servidor = socket(AF_INET, SOCK_STREAM)
socket_servidor.bind(('', 10000))
socket_servidor.listen()
print('Servidor listo en el puerto 10000')

while True:
    socket_conexion, direccion = socket_servidor.accept()
    recibido = socket_conexion.recv(4096).decode().rstrip('\r\n')
    partes = recibido.split(';')

    peticion = partes[0].strip().upper()
    print('Peticion de', direccion[0], ':', recibido)  

    try:
        if peticion == 'BUSCAR' and len(partes) >= 2:
            ingredientes = separar_ingredientes(partes[1])
            respuesta = consultas.buscar_recetas(ingredientes)  # Llamamos a la función del programa (consultas.py) que recibe la lista de ingredientes y devuelve las 5 mejores recetas

        elif peticion == 'COMPRAR' and len(partes) >= 3:
            id_receta = int(partes[1].strip())
            ingredientes = separar_ingredientes(partes[2])

            receta = consultas.receta_por_id(id_receta, ingredientes)  # Llamamos a la función que crea el diccionario de la receta
            if receta is None:
                respuesta = {'error': 'Receta no encontrada'}
            else:
                respuesta = {
                    'receta': consultas.info_receta(receta),
                    'cesta': [],
                    'sin_producto': [],
                    'precio_total': 0.0}

                if consultas.consum:
                    cesta, total, sin_producto = consultas.calcular_compra_receta(receta)
                    respuesta['cesta'] = cesta
                    respuesta['sin_producto'] = sin_producto
                    respuesta['precio_total'] = total
        else:
            respuesta = {'error': 'Petición no válida'}

    except Exception as error:
        respuesta = {'error': str(error)}

    # convertimos el diccionario en texto mediante json.dumps
    texto = json.dumps(respuesta, ensure_ascii=False) + '\n'
    socket_conexion.sendall(texto.encode())

    socket_conexion.close()