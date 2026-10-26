from __future__ import annotations

import socket

from common.protocol import send_json, recv_json

from client.rpc_client import RPCClient

# Sustituir por IP/DNS de EC2 al desplegar
# En la misma instacia se deja asi.
HOST = "127.0.0.1"  
PORT = 5000


def main():

    # Creamos el cliente con los datos del servidor.
    rpc = RPCClient(HOST, PORT)

    try:
        # Llamamos e imprimimos todos los resultados de todos los procedimientos remotos se han definido en procedures.py.
        # Cada llamada envía una petición y devuelve el resultado remoto.
        print(rpc.call("sumar", 4, 7))         
        print(rpc.call("multiplicar", 3, 5))  
        print(rpc.call("potencia", 2, 3))    
        print(rpc.call("restar", 9, 4))      
        print(rpc.call("dividir", 10, 2))     
        print(rpc.call("tarea_lenta", 2)) 

    # En el caso de que exista alguno los errores que estan definidos 
    # y que comunica RPCClient.call(), se imprimen por pantalla.
    except (RuntimeError, ConnectionError, TimeoutError, ValueError) as excepcion:
        print("Error en la llamada RPC:", excepcion)


if __name__ == "__main__":
    main()
