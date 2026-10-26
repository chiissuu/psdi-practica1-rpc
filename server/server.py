""" 
Servidor TCP 

He explicado todo lo que se hace aparte de los TODO's ya que habia elementos 
que no sabia lo que estaban haciendo.

En los comentarios que aparezca TODO es todo lo que he tenido que añadir para llevar acabo la practica.
"""

from __future__ import annotations

import socket

from common.protocol import send_json, recv_json

# TODO. Necesitamos importar la clase RPCServer, que permite crear un objeto
# con el registro de procedimientos y los métodos register() y dispatch().
from server.rpc_server import RPCServer

# TODO. Importamos las funciones que este servidor ofrecerá a los clientes.
# Estas funciones están definidas en procedures.py.
from server.procedures import sumar, multiplicar, potencia, tarea_lenta, restar, dividir

# Definimos el host y el puerto del servidor.
HOST = "0.0.0.0"
PORT = 5000

# TODO. Creamos el objeto que va a registrar y ejecutar 
# los porcedimientos que vengan en las peticiones del client
# Su constructor prepara el diccionario vacío self._procedures,
# donde guardaremos los procedimientos disponibles.
rpc_server = RPCServer()

# TODO. Registramos los procedimientos que podrá solicitar el cliente.
# Cada llamada a register() recibe: Un nombre de texto y una función de Python
# Ejemplo de como funciona internamente: register("sumar", sumar) guarda: self._procedures["sumar"] = sumar
# Importate, pasamos las funciones sin paréntesis porque queremos guardarlas, no ejecutarlas todavía
rpc_server.register("sumar", sumar)
rpc_server.register("multiplicar", multiplicar)
rpc_server.register("potencia", potencia)
rpc_server.register("tarea_lenta", tarea_lenta) 
rpc_server.register("restar", restar)
rpc_server.register("dividir", dividir)


def main():

    # Avisamos cuando se ejecute este server.py la información del servidor que hemos definido.
    print(f"Servidor escuchando en {HOST}:{PORT}")

    # Se crea un socket IPv4 (AF_INET) que utiliza TCP (SOCK_STREAM).
    # Con el with controlamos el socket, se termina el socket cuando se salga de él.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:

        # Si se reinicia el servidor, se facilita reutiliza la direccion mediante:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        # Se asocia el socket con la direccion y el puerto definidos:
        server_socket.bind((HOST, PORT))

        # El socket acepta conexiones entrantes:
        server_socket.listen()

        # Vamos a mentener al servidor escuchando con un bucle while para atender a los clientes continuamente.
        while True:

            # Se espera hasta que se conecte un cliente.
            # Y una vez se conecte, al servidor se le devuelve un socket y su dirección
            # para relaizar la comunicación.
            client_socket, address = server_socket.accept()

            # with que va a controlar el el cierre de la conexión con el cliente.
            with client_socket:

                # Mostramos un mensaje al servidor cuando se tenga una conexión con un cliente
                # exponiendo su dirección.
                print(f"Conexión recibida desde {address}")
                
                try:

                    # Recibimos la petición del cliente en json. 
                    # Y la procesamos para que sea un diccionario para trabajar con la request.
                    request = recv_json(client_socket)

                    # Imprimimos en el servidor su mensaje.
                    print("Mensaje recibido:", request)

                    # TODO. Sustituimos la respuesta temporal que nos dicen por la respuesta que devuelve dispatch().
                    # Pasamos a dispatch() el diccionario request recibido del cliente.
                    # El método valida la petición, busca la función registrada y la ejecuta con los argumentos indicados.
                    # Guardamos en response el diccionario que devuelve: Si todo funciona: {"status": "ok", "result": resultado}. O si ocurre un error: {"status": "error", ...}.
                    response = rpc_server.dispatch(request)

                    # Convertimos la respuesta en JSON y la enviamos al cliente.
                    send_json(client_socket, response)


                # En el caso en el que haya existido algún porblema
                # al recibir la petición del cliente se activa la excepción.
                except Exception as exc:
                    print(f"Error atendiendo la conexión: {exc}")

            # TODO (alumno):
            # Esta implementación es secuencial.
            # Modificarla al final de la práctica para atender
            # múltiples clientes simultáneamente.


if __name__ == "__main__":
    main()
