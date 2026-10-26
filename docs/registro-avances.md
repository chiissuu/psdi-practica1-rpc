# Registro de avances

[Volver al índice](README.md) · [Plan de desarrollo](plan-desarrollo.md)

## 2026-10-20 — Preparación del contexto y documentación

- Leídos los ejemplos anteriores, los archivos proporcionados y el enunciado. Consultadas las secciones de las presentaciones relacionadas con la práctica.
- Acordados el orden de diez pasos y el trabajo local con traslado mediante WinSCP y ejecución desde PuTTY.
- Creada la carpeta `docs` y enlazada desde el README del proyecto.
- No se han completado TODO ni se ha comenzado la etapa de implementación.
- En el código inicial, el servidor devuelve `RPC_NOT_IMPLEMENTED`; aún no ejecuta el procedimiento solicitado.

### Comprobaciones iniciales

Se intentó ejecutar la prueba proporcionada del protocolo. En el entorno local de herramientas se bloqueó al crear `socket.socketpair()`. Una comprobación aislada también quedó esperando en esa creación y se detuvo al superar ocho segundos.

La prueba no se considera superada ni demuestra un fallo del protocolo. Está pendiente comprobarla en el entorno de trabajo del usuario.

### Archivos de esta preparación

- `README.md`: enlace a la documentación.
- `docs/README.md`: índice y uso en Obsidian.
- `docs/contexto.md`: contexto, organización y decisiones acordadas.
- `docs/plan-desarrollo.md`: lista de pasos pendientes.
- `docs/registro-avances.md`: seguimiento y plantilla para los próximos pasos.

WinSCP: esta preparación añade documentación; no requiere actualizar archivos de ejecución en las instancias AWS.

## 2026-10-20 — Paso 1: comunicación inicial comprobada en AWS

**Estado:** comprobado con las salidas aportadas por el usuario desde dos sesiones de PuTTY en la misma instancia.

Desde la raíz de `practica_rpc`, se ejecutó en una sesión:

```bash
python3 -m server.server
```

Salida del servidor:

```text
Servidor escuchando en 0.0.0.0:5000
Conexión recibida desde ('127.0.0.1', 59948)
Mensaje recibido: {'function': 'sumar', 'args': [4, 7]}
```

En la segunda sesión:

```bash
python3 -m client.client_example
```

Salida del cliente:

```text
Enviando: {'function': 'sumar', 'args': [4, 7]}
Respuesta: {'status': 'error', 'error': 'RPC_NOT_IMPLEMENTED'}
```

La respuesta temporal es la esperada: confirma el envío de la petición y la recepción de la respuesta por TCP con el protocolo JSON proporcionado. No se ha ejecutado todavía `sumar` mediante RPC ni se ha probado la conexión entre dos instancias. El puerto de origen `59948` lo asignó el sistema y puede cambiar en otra ejecución.

**Archivos modificados:** ninguno de ejecución en este paso; documentación del resultado en `docs`.

**WinSCP:** no fue necesario cambiar el código proporcionado.

## 2026-10-20 — Paso 2: registro de procedimientos

**Estado:** implementado y comprobado en local. Por acuerdo posterior, se omite la prueba manual individual en AWS y se validará dentro del primer bloque integrado, tras el paso 5.

**Objetivo:** asociar un nombre remoto con una función de Python para que el futuro dispatcher pueda encontrarla.

### Cambio y explicación

En `server/rpc_server.py`, `register()` comprueba con `callable()` que el argumento es invocable. Si no lo es, lanza `TypeError`; si lo es, lo guarda en `self._procedures[name]`.

```python
def register(self, name: str, function: Callable[..., Any]) -> None:
    if not callable(function):
        raise TypeError("El procedimiento debe ser una función invocable.")

    self._procedures[name] = function
```

Se sigue el ejemplo `ContextoAnterior/Ejemplo3/rpc_server.py`. Un nombre repetido sustituye la función anterior, siguiendo el comportamiento de ese ejemplo.

En `rpc.register("sumar", sumar)`, el primer argumento es el nombre que viajará por JSON; el segundo es una referencia a la función del servidor. Registrar no ejecuta la función: escribir `sumar(4, 7)` como segundo argumento pasaría el resultado `11`, que sería rechazado con `TypeError`.

Esta excepción es local al registro de procedimientos. La conversión de errores remotos a respuestas JSON se implementará en los siguientes pasos.

### Aclaración del paso 2: identificar la implementación

El usuario solicita comprender cada cambio y que el código tenga comentarios explicativos. Se han añadido comentarios en `register()` para explicar la validación, la excepción y la asignación al diccionario, sin cambiar su comportamiento.

La implementación del método está en estas instrucciones: `if not callable(function)`, `raise TypeError(...)` y `self._procedures[name] = function`. Antes, el método terminaba con `raise NotImplementedError("Completar RPCServer.register()")`; esa línea se ha sustituido por el registro real.

Las anotaciones de la firma ayudan a leer la interfaz: `name: str` indica un nombre de texto; `Callable[..., Any]`, un objeto invocable con argumentos y resultado de tipos no restringidos por esta anotación; `-> None`, que el método no devuelve un resultado de aplicación. Estas anotaciones no validan los valores por sí mismas: la comprobación efectiva aquí la realiza `callable()`.

El archivo local contiene la implementación. Su copia remota debe actualizarse mediante WinSCP antes de comprobarla en PuTTY.

### Archivos y traslado

| Archivo modificado | Cambio | Actualizar con WinSCP en |
| --- | --- | --- |
| `server/rpc_server.py` | Implementar `register()` y aclarar el registro ya creado en el constructor. | Instancia que ejecuta el servidor. |
| `docs/plan-desarrollo.md` | Marcar el paso 1 y señalar el estado del paso 2. | No necesario para ejecutar. |
| `docs/registro-avances.md` | Guardar resultados e instrucciones. | No necesario para ejecutar. |

### Comprobaciones locales

Comprobados mediante una ejecución aislada de Python, sin sockets:

- Registro de dos funciones con sus nombres, conservando las referencias correctas.
- Rechazo de un valor no invocable con `TypeError`, sin guardarlo en el registro.
- Sustitución de una función al registrar otra con el mismo nombre.
- Independencia de los registros de dos objetos `RPCServer`.

Todas estas comprobaciones pasaron. La comprobación inicial bloqueada con `socket.socketpair()` sigue pendiente; esta prueba del registro no la sustituye.

### Comprobación individual opcional desde PuTTY

Esta prueba se propuso inicialmente. El usuario ha acordado agrupar las comprobaciones manuales, por lo que no es necesario ejecutarla para continuar.

Después de actualizar `server/rpc_server.py` con WinSCP, ejecutar desde la raíz remota de `practica_rpc`:

```bash
python3 - <<'PY'
from server.rpc_server import RPCServer
from server.procedures import sumar

rpc = RPCServer()
rpc.register("sumar", sumar)
assert rpc._procedures["sumar"] is sumar
print("Registro correcto:", list(rpc._procedures))

try:
    rpc.register("incorrecto", 11)
except TypeError as exc:
    assert "incorrecto" not in rpc._procedures
    print("Excepción esperada:", exc)
else:
    raise AssertionError("Se ha aceptado un procedimiento no invocable.")
PY
```

Resultado esperado:

```text
Registro correcto: ['sumar']
Excepción esperada: El procedimiento debe ser una función invocable.
```

Se inspecciona `_procedures` únicamente para comprobar el registro de forma aislada mientras el dispatcher está pendiente. Esta comprobación no requiere arrancar el servidor TCP. Volver a ejecutar el cliente de ejemplo seguirá devolviendo `RPC_NOT_IMPLEMENTED` hasta integrar el dispatcher en el paso 4.

**Preguntas de aprendizaje:** ¿qué diferencia hay entre pasar `sumar` y `sumar(4, 7)`? ¿Por qué se utiliza un diccionario? ¿Por qué conviene rechazar un procedimiento no invocable al registrarlo?

**Git:** mensaje propuesto al cerrar y comprobar el paso: `Paso 2: implementar registro de procedimientos`. El usuario realizará el commit y la subida.

**Siguiente paso:** implementar el dispatcher cuando el usuario indique continuar.

## 2026-10-20 — Paso 3: prototipo comentado del dispatcher

**Estado:** prototipo local preparado para que el usuario lo estudie y modifique. Pendiente la integración con servidor y cliente RPC y su comprobación manual al terminar el paso 5.

**Cambio de ritmo acordado:** conservar el orden de desarrollo y las explicaciones por función, agrupando las comprobaciones manuales en tres bloques: RPC básica, errores y procedimientos adicionales, y concurrencia y dos instancias AWS.

**Archivo de código:** `server/rpc_server.py`, método `dispatch()`.

### Flujo del prototipo

1. Recibe un diccionario de Python y comprueba el formato básico.
2. Lee `function` y `args` con `get()`. Si falta `args`, utiliza `[]`.
3. Busca la referencia a la función en `self._procedures`, previamente guardada por `register()`.
4. Ejecuta la función con `function(*args)`: por ejemplo, una lista `[4, 7]` se convierte en dos argumentos separados.
5. Devuelve un diccionario con el resultado o con los datos del error.

`dispatch()` no abre sockets ni convierte texto JSON. La recepción y el envío seguirán utilizando `common/protocol.py` cuando se integre en `server/server.py`.

### Errores básicos del prototipo

- `BAD_REQUEST`: la petición no es un diccionario, el nombre no es texto no vacío o los argumentos no son una lista.
- `PROCEDURE_NOT_FOUND`: el nombre solicitado no está registrado.
- `EXECUTION_ERROR`: la llamada a la función ha lanzado una excepción. Se envía `str(exc)` en `message`, no el objeto de excepción.

En el bloque de errores se distinguirán los argumentos incorrectos de las excepciones internas del procedimiento y se tratarán los resultados no serializables a JSON. Por ahora, ambas clases de excepciones de la llamada se comunican como `EXECUTION_ERROR`.

### Traslado y pruebas manuales

Comprobaciones locales del prototipo superadas: suma correcta, formato inválido, procedimiento inexistente, llamada sin argumentos y conversión de excepciones en respuestas de error. Estas comprobaciones se han hecho directamente sobre `RPCServer`, sin sockets ni cambios adicionales en el código de aplicación.

El archivo que habrá que actualizar con WinSCP es `server/rpc_server.py` en la instancia del servidor. Se puede agrupar su traslado con los siguientes cambios del primer bloque.

La aplicación TCP todavía devuelve `RPC_NOT_IMPLEMENTED`: su integración se desarrollará en el paso 4. No se solicita ninguna prueba individual desde PuTTY en este avance.

**Preguntas de aprendizaje:** ¿qué contiene `request` al entrar? ¿Qué devuelve `get()` si falta una clave? ¿Por qué se necesita `*args`? ¿Qué diferencia hay entre registrar una función y ejecutarla? ¿Por qué se transforma la excepción en un diccionario?

**Siguiente trabajo:** resolver las dudas del prototipo y continuar con la integración en `server/server.py` cuando el usuario lo indique.

## Plantilla para el siguiente avance

Copiar este bloque al registrar un paso y sustituir los campos pendientes.

### AAAA-MM-DD — Paso N: título

**Estado:** pendiente / en curso / comprobado.

**Objetivo:** qué comportamiento se pretende conseguir.

**Cambios y motivo:** qué se ha implementado y por qué se ha elegido esta solución.

| Archivo modificado | Cambio | Actualizar con WinSCP en |
| --- | --- | --- |
| Ruta relativa a la raíz del proyecto | Descripción | Cliente / servidor / ambas / no necesario |

**Comprobaciones:** indicar máquina, directorio de ejecución, comando, resultado esperado y resultado observado. Añadir evidencia de errores o pruebas pendientes cuando corresponda.

**Decisiones y dificultades:** causa de los problemas encontrados y corrección aplicada.

**Preguntas de aprendizaje:** conceptos que conviene explicar o repasar.

**Git:** mensaje de commit propuesto y referencia al commit cuando el usuario lo haya creado.

**Siguiente paso:** avance previsto según el plan, cuando el usuario indique continuar.
