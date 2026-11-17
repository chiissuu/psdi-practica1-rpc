# Guion de pruebas y vídeo - Práctica 1 RPC

**Objetivo indicado por el profesor:** mostrar las ejecuciones y sus resultados para que pueda comprobar el funcionamiento sin ejecutar él el proyecto. Grabar los comandos y sus salidas; explicar brevemente qué demuestra cada prueba.

**Duración máxima: 5 minutos.** Reparto orientativo:

| Tiempo | Qué mostrar |
| --- | --- |
| 0:00–0:15 | Identificar las instancias y el programa que ejecutará cada una. |
| 0:15–1:10 | Llamadas correctas, errores, timeout y conexión rechazada. |
| 1:10–2:15 | Dos clientes atendidos concurrentemente. |
| 2:15–3:55 | Comunicación entre instancias y llamada desde el PC a EC2. |
| 3:55–4:30 | Las dos pruebas automáticas terminando en `OK` y cierre. |

## Preparación antes de grabar

- Guardar y trasladar los archivos actualizados mediante WinSCP. Preparar las sesiones SSH y las ventanas necesarias.
- Ejecutar los comandos Linux desde `~/practica_rpc`. Mantener visibles los nombres/IP del prompt y un tamaño de letra legible.
- En Antonio, dejar `client/client_example.py` con `HOST = "127.0.0.1"` para la prueba local. En Enrique, utilizar `HOST = "172.31.28.140"` para la prueba entre instancias. Ambos usan `PORT = 5000`.
- Comprobar que la versión utilizada cumple Python 3.10 o superior, según el README.
- Para la llamada desde el PC del punto 3, preparar el proyecto local y permitir TCP/5000 en Antonio desde la IP pública del PC (`My IP`). Esa regla se añade a la que permite las llamadas privadas de Enrique.
- Ensayar la secuencia completa antes de grabar. Las conexiones, claves y configuraciones pueden quedar preparadas; durante el vídeo se deben ejecutar las pruebas.

`client_example.py` contiene las llamadas correctas y las pruebas de excepciones. La concurrencia se demuestra manualmente en el punto 2, con dos clientes en ventanas distintas.

## 1 · Primera prueba: ejecución básica y excepciones

Dos PuTTY conectados a Antonio Recio: uno ejecuta el servidor y otro el cliente local.

Para esta prueba local, el `HOST` de `client/client_example.py` debe ser `"127.0.0.1"`, con `PORT = 5000`.

**PuTTY servidor:**

```bash
python3 -m server.server
```

**PuTTY cliente:**

```bash
python3 -m client.client_example
```

**Qué debe verse:** escribir o pegar los comandos, ejecutarlos y dejar visibles las peticiones del servidor y esta salida del cliente:

```text
11
15
8
5
5.0
2
PROCEDURE_NOT_FOUND: El servidor no ha podido completar la peticion.
EXECUTION_ERROR: sumar() missing 1 required positional argument: 'b'
EXECUTION_ERROR: division by zero
Se ha agotado el tiempo de espera al comunicar con el servidor.
```

**Explicación breve:** las seis primeras líneas son resultados correctos; las siguientes corresponden a fallos provocados deliberadamente para comprobar su gestión. El timeout deja de esperar en el cliente, pero no cancela la tarea del servidor.

**Prueba de ConnectionError:** esperar a que termine la tarea de la prueba anterior, detener el proceso servidor con `Ctrl+C` y repetir el comando del cliente. La instancia EC2 sigue encendida.

Debe verse el mensaje `No se ha podido completar la comunicacion con el servidor.` Reiniciar después el servidor para continuar.

## 2 · Segunda prueba: concurrencia

Tres PuTTY conectados a Antonio: un servidor y dos clientes. Colocar las dos ventanas cliente visibles al mismo tiempo.

**PuTTY servidor:** volver a arrancar la versión con el pool de dos trabajadores:

```bash
python3 -m server.server
```

**En ambos PuTTY cliente:** entrar en Python:

```bash
python3
```

Cuando aparezca `>>>`, preparar el cliente en cada ventana:

```python
from client.rpc_client import RPCClient
rpc = RPCClient("127.0.0.1", 5000, timeout=20)
```

**Cliente 1:** iniciar una tarea lenta:

```python
rpc.call("tarea_lenta", 10)
```

**Cliente 2:** mientras el primero espera, ejecutar:

```python
rpc.call("sumar", 4, 7)
rpc.call("multiplicar", 3, 5)
rpc.call("restar", 9, 4)
rpc.call("dividir", 10, 2)
```

**Resultado esperado:** el cliente 2 recibe `11`, `15`, `5` y `5.0` antes de que termine la tarea lenta. El cliente 1 recibe `10` tras unos diez segundos.

**Qué demuestra:** el servidor atiende las peticiones de un cliente mientras otro sigue esperando su resultado.

**Qué grabar:** lanzar la tarea lenta y, antes de que termine, ejecutar las operaciones rápidas en la otra ventana. Mantener visibles los dos clientes hasta que se muestre el resultado `10`.

**Explicación breve:** el pool tiene dos trabajadores; mientras uno atiende la espera de diez segundos, otro puede responder a las operaciones rápidas. Tener dos terminales abiertas no demuestra concurrencia por sí solo: los resultados rápidos deben llegar mientras la tarea lenta sigue pendiente.

Salir de los intérpretes con `exit()` cuando se necesiten esas ventanas para comandos de terminal. El servidor queda ejecutándose para el siguiente apartado.

## 3 · Comunicación entre dos instancias

**Estado: comprobada el 28/10/2026**, con las salidas aportadas desde las dos instancias.

| Instancia | Función | IP pública para PuTTY/WinSCP | IP privada para RPC |
| --- | --- | --- | --- |
| Enrique Pastor | Cliente | `54.84.66.233` | `172.31.26.97` |
| Antonio Recio | Servidor | `52.202.192.94` | `172.31.28.140` |

Ambas instancias están en la misma VPC y subred. El grupo asociado al servidor debe permitir entrada TCP/5000 desde `172.31.26.97/32`; el cliente debe tener permitida la salida correspondiente.

**Configuración en Antonio, `server/server.py`:**

```python
HOST = "0.0.0.0"
PORT = 5000
```

**Configuración en Enrique, `client/client_example.py`:**

```python
HOST = "172.31.28.140"
PORT = 5000
```

**PuTTY de Antonio:** mantener el servidor ejecutándose. Si se había detenido, arrancarlo una sola vez:

```bash
python3 -m server.server
```

**PuTTY de Enrique:** ejecutar después el cliente:

```bash
python3 -m client.client_example
```

**Qué grabar:** mostrar el prompt de Enrique (`ip-172-31-26-97`), ejecutar el cliente y mostrar también las nuevas peticiones en Antonio (`ip-172-31-28-140`).

**Salida esperada en Enrique, ya comprobada:**

```text
11
15
8
5
5.0
2
PROCEDURE_NOT_FOUND: El servidor no ha podido completar la peticion.
EXECUTION_ERROR: sumar() missing 1 required positional argument: 'b'
EXECUTION_ERROR: division by zero
Se ha agotado el tiempo de espera al comunicar con el servidor.
```

**Extracto de la salida obtenida en Antonio:**

```text
Servidor escuchando en 0.0.0.0:5000
Conexion recibida desde ('172.31.26.97', 38146)
Mensaje recibido: {'function': 'sumar', 'args': [4, 7]}
...
Conexion recibida desde ('172.31.26.97', 38222)
Mensaje recibido: {'function': 'dividir', 'args': [10, 0]}
Conexion recibida desde ('172.31.26.97', 38238)
Mensaje recibido: {'function': 'tarea_lenta', 'args': [2]}
```

**Qué explicar:** Enrique solicita las operaciones y Antonio las ejecuta. La dirección de origen `172.31.26.97`, distinta de la del servidor, confirma la comunicación entre instancias. Los puertos de origen pueden cambiar en cada ejecución. Los tres mensajes de error y el timeout son resultados esperados de las pruebas deliberadas.

### Llamada desde el ordenador del alumno a EC2

El enunciado pide también funcionamiento entre el PC y EC2. Esta comprobación debe prepararse y ensayarse antes de grabar; la prueba entre dos EC2 no acredita por sí sola este escenario.

Con el servidor de Antonio activo, abrir PowerShell en el PC y ejecutar desde la raíz local del proyecto:

```powershell
cd "C:\Users\jesus\OneDrive\Escritorio\PSDI\P1\practica_rpc_proporcionada\practica_rpc"
python -c "from client.rpc_client import RPCClient; print(RPCClient('52.202.192.94', 5000).call('sumar', 4, 7))"
```

**Qué debe verse:** la terminal es PowerShell del PC, devuelve `11` y aparece la petición correspondiente en Antonio. Aquí se utiliza la IP pública de Antonio; entre instancias se utilizaba su IP privada.

## 4 · Pruebas automáticas y cierre

En un PuTTY de Antonio que esté libre, desde la raíz del proyecto:

```bash
python3 -m unittest discover -s tests -v
```

**Qué debe verse:** `test_send_and_receive_json` y `test_rpc_sumar` terminan en `ok`; el resumen indica dos pruebas y `OK`, sin `skipped`. Esta ejecución ya se ha comprobado correctamente en Antonio.

**Explicación breve:** una prueba comprueba el transporte JSON; la otra, el registro y la ejecución de `sumar` mediante el dispatcher. Las pruebas de red real y concurrencia se han mostrado en los apartados anteriores.

**Cierre del vídeo:** resumir en una frase que se han mostrado las operaciones, los errores, el timeout, la atención concurrente y las llamadas entre máquinas. Reservar la explicación extensa del código para la memoria y la defensa.
