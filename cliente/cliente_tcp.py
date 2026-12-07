# Cliente TCP de CeroAlCubo
# Peticiones:
#   BUSCAR;ing1,ing2,...
#   COMPRAR;id_receta;ing1,ing2,...

from socket import *
import json


def enviar_peticion(peticion):
    socket_cliente = socket(AF_INET, SOCK_STREAM)
    socket_cliente.connect(('localhost', 10000))
    socket_cliente.send(peticion.encode())

    recibido = b''
    datos = socket_cliente.recv(4096)
    while datos != b'':
        recibido = recibido + datos
        datos = socket_cliente.recv(4096)

    socket_cliente.close()
    return json.loads(recibido.decode())


ingredientes = input('Ingredientes que tienes (separados por comas): ')

recetas = enviar_peticion('BUSCAR;' + ingredientes)

if 'error' in recetas:
    print(recetas['error'])
elif len(recetas) == 0:
    print('No hay recetas con esos ingredientes')
else:
    for i in range(len(recetas)):
        print(i + 1, '-', recetas[i]['titulo'])
        print('   Tienes:', ', '.join(recetas[i]['encontrados']))
        if len(recetas[i]['faltan']) == 0:
            print('   No te falta nada')
        else:
            print('   Te falta:', ', '.join(recetas[i]['faltan']))

    num = int(input('Numero de la receta: '))
    id_receta = recetas[num - 1]['id']

    compra = enviar_peticion('COMPRAR;' + str(id_receta) + ';' + ingredientes)

    if 'error' in compra:
        print(compra['error'])
    else:
        print('Receta:', compra['receta']['titulo'])
        print('Enlace:', compra['receta']['enlace'])
        print('Lista de la compra:')
        if len(compra['cesta']) == 0 and len(compra['sin_producto']) == 0:
            print('   Tienes todo, no hace falta comprar nada')

        for producto in compra['cesta']:
            ingrediente = producto['ingrediente']
            if producto['cantidad_receta'] != '':
                ingrediente = ingrediente + ' (' + producto['cantidad_receta'] + ')'
            print('  ', ingrediente, '->', producto['producto'], '|', producto['marca'], '|', producto['formato'], '|', producto['precio_eur'], 'euros')

        for ingrediente in compra['sin_producto']:
            print('  ', ingrediente, '-> no esta en Consum')
        print('Total:', compra['precio_total'], 'euros')