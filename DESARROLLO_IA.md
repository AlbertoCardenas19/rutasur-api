# Apoyo de IA y auditoría de RutaSur

La revisión se hizo sobre el código recibido en `1960152` y los cambios de la rama `work`. Se usaron los criterios enviados en el mensaje. No se recibió un archivo independiente con la pauta ni el video. No se atribuyen a esta versión pruebas del video o de otros proyectos.

## Estado inicial

| Estado | Evidencia |
|---|---|
| Implementado y comprobado | Se instalaron las dependencias originales, se aplicaron migraciones en una instancia aislada de MariaDB y pasó el chequeo de Django. La consulta sin credenciales respondió 401 en JSON. El SQL restaurado cumplió los mínimos antes de retirar el comando de demostración. |
| Implementado pero no comprobado inicialmente | El código incluía vistas con funciones para los cuatro recursos, JWT, grupos, filtros, validaciones y protección de relaciones. La colección inicial incluía solicitudes de eliminación y consulta posterior. No se ejecutó la colección original con sus credenciales. |
| Pendiente al inicio | Documentación, pruebas Django, limpieza de plantilla, protección de credenciales, actualización de categoría en Postman y correcciones del flujo de solicitudes. |

## Intervención de IA

Codex revisó modelos, serializadores, permisos, vistas, configuración, historial disponible y archivos de entrega. Preparó el entorno, editó código y documentación y ejecutó los controles indicados abajo. No se infieren acciones del estudiante.

- Se retiraron el comando de demostración, sus paquetes vacíos, el módulo de administración sin registros y comentarios de plantilla. Se conservaron las migraciones, ASGI, WSGI y la explicación sobre la normalización del RUT.
- Se mantuvieron rutas, modelos, estados, permisos y respuestas exitosas. Se ajustaron textos de validación y eliminación protegida. El manejador de errores parte de la respuesta de DRF para conservar el estado HTTP, las cabeceras y las claves JSON.
- Se corrigieron el cuerpo de renovación JWT, encabezados fijos, asignación del ID de categoría, referencias a datos creados durante la ejecución y aserciones que se ejecutaban antes de recibir la respuesta. Se añadieron actualización de categoría y casos de validación.
- Se añadieron pruebas de permisos, actualización parcial, protección de relaciones, diagnóstico, normalización, duplicados y errores JSON. Se documentó la matriz aprobada de Administrador y Tecnico en el README.

## Seguridad aplicada

Las claves de Django y de la base ya se leían del entorno en ambos commits revisados. Se desactivó la depuración por defecto para reducir la exposición de trazas y se limitaron los hosts a direcciones locales. Se añadieron exclusiones para informes, cachés y entornos de Postman. Se incluyó el soporte RSA de PyMySQL para la autenticación de MySQL 8.

**Es necesario rotar las contraseñas que figuraban en la colección versionada y cualquier reutilización de ellas.** Se sustituyeron por variables y se verificó que los campos exportados de tokens estén vacíos. Las versiones anteriores siguen en Git. No se reescribió el historial. El respaldo conserva los usuarios, grupos y datos de contacto. Los dos hashes originales se reemplazaron por contraseñas inutilizables en la versión actual del respaldo. Los hashes anteriores permanecen en el historial Git. Antes de compartirlo, revisar la autorización para distribuir esos datos y limitar el acceso. No se borraron usuarios ni se modificó el archivo SQL.

## Resultado de la rama revisada

| Control ejecutado | Resultado |
|---|---|
| Instalación en el entorno virtual y `python -m pip check` | Dependencias compatibles en Python 3.12 |
| `python -m compileall -q manage.py rutaSurAPI taller` y `python manage.py check` | Sin errores |
| MySQL 8.0.46, instancia local aislada por socket | Migraciones desde cero correctas. `makemigrations --check --dry-run` sin cambios. Arranque de Django y GET de clientes sin token con 401 JSON |
| Restauración independiente en MySQL 8.0.46 y `migrate --check` | Sin migraciones pendientes. 3 clientes, 2 categorías activas y 1 inactiva, 4 vehículos de 3 propietarios y 6 órdenes vinculadas, 2 por cada estado |
| `python manage.py test` | 4 pruebas aprobadas en la base temporal de Django |
| Colección mediante Newman sobre la copia temporal del respaldo | 50 solicitudes, 55 aserciones aprobadas y 0 fallos. Incluyó inicio y renovación JWT, CRUD de los cuatro recursos, filtros, reglas con 400, falta de token con 401, permiso denegado con 403 y cuatro consultas con 404 tras eliminar |

Las pruebas de escritura usaron bases temporales y cuentas de prueba con contraseñas efímeras. Las primeras ejecuciones de Newman revelaron errores en los encabezados y en el momento de ejecutar aserciones. Los resultados de la tabla corresponden a la colección corregida.

**Implementado pero sin comprobar en el entorno de destino.** La receta de Ubuntu no se ejecutó en una instalación limpia de Ubuntu. Se usó una máquina Debian con paquetes firmados de MySQL de Ubuntu. No se comprobó el inicio de sesión con las cuentas originales del respaldo ni la interfaz gráfica de Postman.

**Pendiente.** Contrastar la entrega con la pauta original si se facilita, rotar las credenciales expuestas y revisar la privacidad del respaldo antes de distribuirlo. El entorno de nube se guardó como borrador. Quedan fuera de estas pruebas la publicación y el inicio de una tarea nueva desde esa publicación.
