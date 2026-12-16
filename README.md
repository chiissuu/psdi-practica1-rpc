# Sistema RPC con Python, TCP y JSON

Sistema de llamadas a procedimientos remotos desarrollado para la práctica 1 de Programación de Sistemas Distribuidos (PSDI), a partir de la plantilla y los ejemplos trabajados en clase.

El cliente solicita operaciones a un servidor local o desplegado en Amazon EC2. La comunicación utiliza TCP y JSON, sin frameworks RPC ni dependencias externas.

## Funcionalidades

- Seis procedimientos remotos: `sumar`, `multiplicar`, `potencia`, `restar`, `dividir` y `tarea_lenta`.
- Registro de funciones por nombre y ejecución mediante un dispatcher.
- Una conexión TCP por llamada, con cierre del socket al terminar.
- Comprobación de las peticiones y devolución de errores como datos JSON.
- Timeout configurable en el cliente, de cinco segundos por defecto.
- Atención concurrente mediante `ThreadPoolExecutor(max_workers=2)`.
- Cliente de ejemplo con operaciones correctas, errores y timeout.

## Arquitectura

`RPCClient.call()` construye la petición y se encarga de la comunicación. En el servidor, el hilo principal acepta conexiones y las entrega al pool de dos trabajadores. Cada trabajador recibe una petición, llama a `RPCServer.dispatch()` y envía la respuesta.

```mermaid
flowchart LR
    subgraph cliente["Ordenador del cliente"]
        app["Aplicación cliente"] --> rpc["RPCClient.call()"]
    end
    rpc <-->|"TCP 5000: petición y respuesta JSON"| tcp
    subgraph servidor["Servidor local o AWS EC2"]
        tcp["server.py: acepta conexiones"] --> pool["Pool de dos hilos"]
        pool --> dispatcher["RPCServer.dispatch()"]
        dispatcher --> funciones["Procedimientos registrados"]
    end
```

El registro relaciona nombres con funciones de Python. El cliente envía el nombre de una operación y sus argumentos; el servidor ejecuta la función registrada y devuelve su resultado.

Si los dos trabajadores están ocupados, las nuevas tareas esperan en la cola del pool. El timeout del cliente limita sus esperas de comunicación, pero no cancela un procedimiento que ya está ejecutándose en el servidor.

## Protocolo

Cada mensaje contiene una cabecera de **cuatro bytes con la longitud del JSON**, en orden big endian, seguida del contenido codificado en UTF-8. `common/protocol.py` se utiliza en ambos extremos y recibe todos los bytes necesarios antes de interpretar el mensaje.

Petición:

```json
{"function": "sumar", "args": [4, 7]}
```

Respuesta correcta:

```json
{"status": "ok", "result": 11}
```

Respuesta de error:

```json
{"status": "error", "error": "PROCEDURE_NOT_FOUND"}
```

| Situación | Tratamiento |
|---|---|
| Petición con estructura incorrecta | El dispatcher devuelve `BAD_REQUEST`. |
| Nombre no registrado | Devuelve `PROCEDURE_NOT_FOUND`. |
| Argumentos incorrectos o error del procedimiento | Devuelve `EXECUTION_ERROR` y un mensaje. |
| Respuesta RPC de error | El cliente lanza `RuntimeError` con la información recibida. |
| Tiempo de espera agotado | El cliente lanza `TimeoutError`. |
| Fallo de comunicación | El cliente lanza `ConnectionError`. |
| JSON incorrecto o contenido que no es un objeto | Se comunica mediante `ValueError`. |

## Procedimientos disponibles

| Procedimiento | Ejemplo | Resultado |
|---|---|---|
| `sumar(a, b)` | `sumar(4, 7)` | `11` |
| `multiplicar(a, b)` | `multiplicar(3, 5)` | `15` |
| `potencia(a, b)` | `potencia(2, 3)` | `8` |
| `restar(a, b)` | `restar(9, 4)` | `5` |
| `dividir(a, b)` | `dividir(10, 2)` | `5.0` |
| `tarea_lenta(segundos)` | `tarea_lenta(2)` | Espera dos segundos y devuelve `2`. |

`restar` y `dividir` son los dos procedimientos añadidos a los ejemplos de la plantilla.

## Estructura del proyecto

```text
.
├── client/
│   ├── client_example.py
│   └── rpc_client.py
├── common/
│   └── protocol.py
├── server/
│   ├── procedures.py
│   ├── rpc_server.py
│   └── server.py
├── tests/
│   ├── test_rpc.py
│   └── test_security.py
├── docs/
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

La carpeta [docs](docs/README.md) conserva las notas de preparación y seguimiento de la práctica.

## Tecnologías

Python 3.10 o superior y su biblioteca estándar: `socket`, `json`, `struct`, `concurrent.futures` y `unittest`. El despliegue remoto se ha realizado sobre Linux en Amazon EC2.

## Ejecución local

Descargar el proyecto y abrir una terminal en su raíz:

```bash
git clone https://github.com/chiissuu/psdi-practica1-rpc.git
cd psdi-practica1-rpc
python -m server.server
```

El servidor escucha en `0.0.0.0:5000`. En una segunda terminal, desde la misma carpeta:

```bash
python -m client.client_example
```

El cliente utiliza `127.0.0.1:5000`. Muestra los resultados de las operaciones y después los errores preparados en el ejemplo. No es necesario instalar paquetes con pip.

Para realizar una única llamada:

```bash
python -c "from client.rpc_client import RPCClient; print(RPCClient('127.0.0.1', 5000).call('sumar', 4, 7))"
```

El resultado esperado es `11`.

## Despliegue en EC2

1. Preparar una instancia Linux con Python 3.10 o superior.
2. Permitir TCP 5000 en su grupo de seguridad desde la IP del cliente.
3. Copiar el proyecto y ejecutar `python3 -m server.server` desde su raíz.
4. En el ordenador local, cambiar `HOST` en `client/client_example.py` por la IP pública o el DNS de la instancia.
5. Ejecutar `python -m client.client_example`.

Las direcciones del laboratorio pueden cambiar o dejar de estar disponibles; el repositorio permite reproducir el sistema en otro servidor.

## Límites de seguridad

- Hasta 20 conexiones aceptadas, contando las atendidas y las que esperan. Si se alcanza el límite, se cierra la conexión nueva.
- Diez segundos para recibir la cabecera y el cuerpo completos. Recibir bytes sueltos no reinicia ese plazo.
- Mensajes de hasta 64 KiB, conservando el formato original de cuatro bytes más JSON.
- Operaciones aritméticas con números entre -1.000.000 y 1.000.000; exponentes entre -100 y 100.
- `tarea_lenta` acepta esperas entre cero y diez segundos. Las pruebas de dos segundos siguen funcionando.

El servidor sigue utilizando dos trabajadores. Estas comprobaciones no añaden autenticación: al desplegar en EC2 se debe mantener el acceso al puerto restringido a la IP del cliente.

## Pruebas

Desde la raíz del proyecto:

```bash
python -m unittest discover -s tests -v
```

Las dos pruebas originales comprueban el protocolo y la ejecución de `sumar(4, 7)` mediante el dispatcher. Las ocho pruebas de `test_security.py` comprueban los límites de recepción y tamaño, la liberación de trabajadores, los argumentos rechazados y la compatibilidad con las operaciones anteriores.

El cliente de ejemplo permite comprobar, con el servidor arrancado, las seis operaciones, un procedimiento inexistente, argumentos insuficientes, la división entre cero y un timeout. Con el servidor detenido también se puede comprobar el error de conexión.

## Material de clase y licencia

La práctica parte de una plantilla proporcionada en la asignatura, incluido el protocolo TCP/JSON. Sobre ella se han completado el cliente RPC, el registro y dispatcher, la gestión de errores y la concurrencia.

El código desarrollado se distribuye bajo la [licencia MIT](LICENSE). Los materiales y recursos de terceros conservan sus propias licencias.

## Autor

Jesús León Romero — [chiissuu](https://github.com/chiissuu).

La continuación del proyecto está en [P2: Docker y Kubernetes](https://github.com/chiissuu/psdi-practica2-kubernetes).
