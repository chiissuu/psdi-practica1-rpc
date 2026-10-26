# Contexto y forma de trabajo

[Volver al índice](README.md)

## Objetivo

Desarrollar una capa RPC en Python que permita ejecutar procedimientos en un servidor mediante TCP y mensajes JSON. Usar Python 3.10 o superior y únicamente la biblioteca estándar, sin frameworks RPC.

El material proporcionado plantea un cliente en el ordenador del alumno y un servidor en EC2. Para las pruebas finales acordadas se utilizarán dos instancias AWS: una como cliente y otra como servidor.

## Material de referencia

- `P1/ContextoAnterior`: ejemplos anteriores de UDP, TCP, mensajes JSON, stub y RPC genérica. Sirven como referencia de metodología; contienen ejercicios en distintos estados de desarrollo.
- `P1/practica_rpc_proporcionada/practica_rpc`: código sobre el que trabajamos.
- Presentaciones: `Programación Sistemas Distribuidos_Tema_1.pdf` y `Programación Sistemas Distribuidos_Tema_2_Parte_1_v12.pdf`.
- Enunciado: imagen `Práctica 1 (1).png`.

Las presentaciones y la imagen fueron aportadas desde Descargas; no se han copiado a este repositorio.

## Organización del código

| Archivo | Responsabilidad |
| --- | --- |
| `common/protocol.py` | Serializar y transportar mensajes JSON completos por TCP. |
| `client/rpc_client.py` | Implementar `RPCClient.call()` y ocultar la comunicación a la aplicación. |
| `client/client_example.py` | Mostrar el uso del cliente. Inicialmente envía un mensaje explícito. |
| `server/rpc_server.py` | Registrar procedimientos y resolver las peticiones mediante el dispatcher. |
| `server/server.py` | Aceptar conexiones e integrar la capa RPC; posteriormente, atender clientes concurrentes. |
| `server/procedures.py` | Definir los procedimientos remotos. |
| `tests/test_rpc.py` | Contener las pruebas del protocolo y las que añadamos durante el desarrollo. |

## Decisiones acordadas

- Avanzar según el [plan de diez pasos](plan-desarrollo.md), cuando el usuario indique continuar.
- Explicar los cambios antes de aplicarlos, especialmente si afectan a estructura, configuración o dependencias.
- Priorizar soluciones sencillas, mantenibles y educativas, siguiendo los ejemplos de clase.
- Desarrollar en bloques pequeños: explicar qué hace cada bloque antes del cambio y comentar el código para facilitar su comprensión. El usuario modificará los prototipos y preguntará sus dudas antes de avanzar.
- Agrupar las comprobaciones manuales en tres bloques: RPC básica (pasos 2 a 5), errores y procedimientos adicionales (6 y 7), y concurrencia y comunicación entre instancias (8 y 9). No exigir una prueba manual en AWS por cada método; realizar las comprobaciones locales necesarias durante el desarrollo.
- Diagnosticar primero los fallos y aplicar la corrección mínima necesaria.
- Desarrollar en local. El usuario trasladará los cambios a AWS mediante WinSCP y ejecutará los programas mediante PuTTY.
- En cada avance, indicar archivos exactos, destino cliente o servidor, comandos de prueba y resultado esperado.
- El usuario gestiona los commits y las subidas a GitHub. Documentar cada paso completado y comprobado.

## JSON y protocolo

Una llamada como `rpc.call("sumar", 4, 7)` se representará mediante:

```json
{"function": "sumar", "args": [4, 7]}
```

El servidor busca una función registrada y ejecuta la llamada con los argumentos recibidos. Viajan el nombre y los datos; el código de la función permanece en el servidor.

Respuesta correcta:

```json
{"status": "ok", "result": 11}
```

Respuesta de error prevista por el protocolo:

```json
{"status": "error", "error": "PROCEDURE_NOT_FOUND"}
```

El protocolo proporcionado antepone al JSON una cabecera de cuatro bytes con su longitud en big endian. Reutilizaremos `send_json()` y `recv_json()`: TCP puede entregar un mensaje en varios fragmentos.

## Excepciones y timeouts

Durante la implementación se tratarán los errores de conexión, los timeouts, los mensajes incorrectos, los procedimientos inexistentes, los argumentos incorrectos y las excepciones de ejecución.

Los fallos remotos se comunicarán con datos JSON. El cliente interpretará esas respuestas y las convertirá en excepciones que la aplicación podrá capturar con `try/except`. Los objetos de excepción no se enviarán directamente por JSON. Los nombres concretos de las excepciones y los códigos adicionales se definirán en sus pasos correspondientes.

## Ejecución en AWS

Ejecutar desde la raíz de `practica_rpc`, donde están `client`, `server` y `common`.

Servidor:

```bash
python3 -m server.server
```

Cliente, en otra sesión o máquina según la prueba:

```bash
python3 -m client.client_example
```

Pruebas:

```bash
python3 -m unittest discover -s tests -v
```

El cliente inicial apunta a `127.0.0.1:5000`. Para comunicar máquinas distintas habrá que configurar la dirección del servidor y comprobar la conectividad. Los valores concretos se documentarán cuando se realice esa fase.

## Entrega prevista

- Código fuente completo y documentado.
- Vídeo de funcionamiento de cinco minutos como máximo.
- Memoria de dos o tres páginas sobre arquitectura, protocolo, concurrencia y decisiones de diseño.
