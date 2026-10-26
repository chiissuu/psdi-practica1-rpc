# Plan de desarrollo

[Volver al índice](README.md)

Orden aprobado por el usuario. Marcar cada paso cuando esté completado y comprobado; registrar su evidencia en el [registro de avances](registro-avances.md).

1. [x] Comprobar la comunicación inicial entre cliente y servidor con los archivos proporcionados.
2. [x] Implementar el registro de procedimientos en `server/rpc_server.py`.
3. [ ] Implementar el dispatcher para buscar la función, ejecutarla y construir la respuesta.
4. [ ] Integrar `RPCServer` en `server/server.py` y comprobar una petición con `sumar`.
5. [ ] Completar `RPCClient.call()` para realizar llamadas remotas desde el cliente.
6. [ ] Añadir gestión de errores y timeouts y probar los casos de fallo.
7. [ ] Crear al menos dos procedimientos adicionales y comprobar sus resultados.
8. [ ] Añadir concurrencia al servidor y probar varios clientes simultáneamente.
9. [ ] Probar entre dos instancias AWS, una como cliente y otra como servidor.
10. [ ] Ejecutar las pruebas finales y preparar la entrega: código documentado, memoria y vídeo.

Paso actual: **3, prototipo comentado de `dispatch()`**. Registro implementado y comprobado localmente. El usuario revisará y modificará el prototipo para comprenderlo; la primera comprobación manual integrada se hará tras el paso 5.

## Tres bloques de comprobación manual

1. **RPC básica (pasos 2 a 5):** comprobar una llamada completa a `sumar` después de integrar el dispatcher, el servidor y el cliente RPC.
2. **Errores y procedimientos adicionales (pasos 6 y 7):** comprobar resultados correctos, respuestas de error y timeouts.
3. **Concurrencia y dos instancias AWS (pasos 8 y 9):** comprobar atención simultánea y comunicación entre máquinas cuando estén integradas.

La comunicación inicial del paso 1 ya se comprobó. El paso 10 recopilará la validación final y preparará la entrega.

## Dinámica de cada paso

1. Explicar el objetivo, los archivos afectados y el motivo de la solución.
2. Aplicar el cambio local correspondiente al paso.
3. Indicar qué archivos actualizar mediante WinSCP y en qué máquina.
4. Realizar las comprobaciones locales necesarias. Al cerrar cada bloque, comprobar el comportamiento integrado desde PuTTY.
5. Registrar resultados, decisiones y dudas. Dejar el avance preparado para que el usuario lo guarde en Git.

Los errores se tendrán en cuenta desde el primer cambio que los necesite. El paso 6 completará y comprobará su tratamiento de forma sistemática.
