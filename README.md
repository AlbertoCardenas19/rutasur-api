# RutaSur Fleet & Service API

API académica para clientes, categorías de servicio, vehículos y órdenes de trabajo. Usa Django 5.2, Django REST Framework con vistas de función, Simple JWT, MySQL 8 y PyMySQL. El [registro de desarrollo y auditoría](DESARROLLO_IA.md) indica qué se comprobó.

## Instalación local en Ubuntu 24.04

Desde la raíz del repositorio, con Python 3.12 y MySQL 8.0.

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip mysql-server
sudo systemctl start mysql
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
cp -n .env.example .env
chmod 600 .env
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

Guarda la clave generada entre comillas simples en `DJANGO_SECRET_KEY` dentro de tu archivo local `.env`. No la compartas. Si ya tienes una clave, consérvala. `python-dotenv` lee el archivo y respeta las variables exportadas. `PyMySQL[rsa]` incluye el soporte criptográfico para la autenticación de MySQL 8. El archivo de requisitos fija también las dependencias indirectas.

Entra con `sudo mysql`. Elige nombres nuevos si ya existen la base o la cuenta. Detente ante cualquier error de creación. MySQL mostrará una contraseña generada que debes guardar en privado.

```sql
CREATE DATABASE rutasur CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE USER 'rutasur_app'@'127.0.0.1' IDENTIFIED BY RANDOM PASSWORD;
GRANT ALL PRIVILEGES ON rutasur.* TO 'rutasur_app'@'127.0.0.1';
```

Configura `DB_NAME=rutasur`, `DB_USER=rutasur_app`, `DB_PASSWORD` con la contraseña generada entre comillas, `DB_HOST=127.0.0.1` y `DB_PORT=3306`. Deja `DJANGO_DEBUG=false`. La configuración admite solo hosts locales.

### Elige una forma de inicializar la base

**A. Restaurar la entrega completa.** El [respaldo](base%20de%20datos/Dump20261213.sql) de MySQL 8.0.46 contiene tablas, historial de migraciones, datos y usuarios. **Contiene DROP TABLE.** Úsalo exclusivamente en una base nueva y vacía. Comprueba que la primera orden no liste tablas antes de continuar.

```bash
mysql -h 127.0.0.1 -u rutasur_app -p rutasur -e 'SHOW TABLES'
mysql -h 127.0.0.1 -u rutasur_app -p rutasur < "base de datos/Dump20261213.sql"
python manage.py migrate --check
```

Si faltan migraciones, revisa `python manage.py showmigrations` y la versión del respaldo antes de aplicar cambios. El respaldo contiene datos de contacto. Las dos cuentas conservan sus usuarios y grupos, pero sus contraseñas quedaron inutilizables. Después de restaurar, establece nuevas contraseñas privadas con `python manage.py changepassword <usuario>` para cada cuenta que quieras utilizar. Puedes consultar los nombres sin mostrar hashes con `python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"`. Limita la distribución del respaldo a personas autorizadas.

**B. Crear solo la estructura.** En otra base nueva y vacía, sin importar el SQL, ejecuta `python manage.py migrate`. Esta vía no carga datos. Para ejecutar toda la colección crea al menos una categoría inactiva con una cuenta administradora o usa la opción A en una copia desechable.

### Cuentas y permisos

Si prefieres crear cuentas adicionales, ejecuta `python manage.py shell` en la base de desarrollo. Elige nombres nuevos. El ejemplo solicita las contraseñas sin mostrarlas y no modifica cuentas existentes.

```python
from getpass import getpass
from django.contrib.auth.models import Group, User

for nombre, rol in [('admin_local', 'Administrador'), ('tecnico_local', 'Tecnico')]:
    grupo, _ = Group.objects.get_or_create(name=rol)
    usuario = User.objects.create_user(nombre, password=getpass(nombre + ' '))
    usuario.groups.add(grupo)
```

Para asignar un grupo a un usuario existente, recupera la cuenta con `User.objects.get(username='nombre_local')` y usa `usuario.groups.add(grupo)` con el grupo correspondiente. Revisa los grupos anteriores porque los permisos se acumulan. Para cambiar una contraseña usa `python manage.py changepassword nombre_local`.

La matriz es un **supuesto aprobado**. La pauta menciona roles sin detallar sus permisos, según las instrucciones de entrega.

| Grupo | Clientes, categorías y vehículos | Órdenes |
|---|---|---|
| Administrador | CRUD completo | CRUD completo |
| Tecnico | Solo consulta | Consulta, creación y actualización |

Los superusuarios tienen acceso completo. Una cuenta común sin grupo autorizado no puede acceder a los recursos.

### Arranque y pruebas

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py runserver 127.0.0.1:8000
```

Para las pruebas de Django usa una instancia local aislada. Verifica que `test_rutasur` esté libre. Concede allí `GRANT ALL PRIVILEGES ON test_rutasur.* TO 'rutasur_app'@'127.0.0.1';` desde MySQL y ejecuta `python manage.py test`. Django crea y elimina esa base de prueba. Si solicita borrar una base existente, cancela.

## Uso de la API

Envía JSON con `Content-Type: application/json`. Conserva las barras finales.

| Ruta | Método y función |
|---|---|
| `/api/token/` | POST con `username` y `password`. Devuelve `access` (15 minutos) y `refresh` (1 día) |
| `/api/token/refresh/` | POST con `{"refresh":"{{refresh_admin}}"}` para obtener otro `access` |
| `/api/clientes/` | GET y POST |
| `/api/categorias/` | GET y POST. El filtro `?activa=true` acepta también `false`, `1` y `0` |
| `/api/vehiculos/` | GET y POST |
| `/api/ordenes/` | GET y POST |

Para los cuatro recursos envía `Authorization: Bearer {{token_admin}}` o el token técnico. Agrega `<id>/` a cada ruta para GET, PUT completo, PATCH parcial o DELETE. Por ejemplo, `/api/ordenes/7/`. Se devuelve 201 al crear y 200 al consultar, actualizar o eliminar. Los errores usan 400 para validación o eliminación protegida, 401 para autenticación, 403 para permisos y 404 para registros inexistentes. Consulta `detail` o la clave del campo rechazado.

### Ejemplos de creación en orden

Envía cada objeto por separado. Sustituye las referencias numéricas por los identificadores devueltos en tu base.

**Cliente** · El RUT acepta puntos y se almacena sin ellos. No admite espacios. El correo se guarda en minúsculas. Ambos son únicos.

```json
{"rut":"12.345.678-k","nombre":"Ejemplo","correo":"cliente@example.com","telefono":"123456789"}
```

**Categoría** · El nombre es único.

```json
{"nombre":"Frenos","descripcion":"Inspección del sistema de frenos","activa":true}
```

**Vehículo** · Patente única de 6 a 10 caracteres alfanuméricos y año entre 1960 y 2027.

```json
{"patente":"ABCD12","marca":"Marca","modelo":"Modelo","anio":2024,"propietario":1}
```

**Orden** · Folio único, categoría activa y costo positivo. Los estados son INGRESADA, EN_REPARACION y FINALIZADA. El último requiere al menos 15 caracteres de diagnóstico tras quitar los espacios de los extremos.

```json
{"folio":"OT-100","vehiculo":1,"categoria":1,"estado":"INGRESADA","costo_total":"45000.00"}
```

Ejemplo de PATCH para finalizar una orden.

```json
{"estado":"FINALIZADA","diagnostico":"Se ajustaron los frenos delanteros."}
```

Las órdenes protegen sus vehículos y categorías contra eliminación. Eliminar un cliente elimina sus vehículos en cascada si ninguna orden lo impide.

## Postman

1. Importa [la colección](postman/RutaSur%20API.postman_collection.json). Usa una copia temporal del respaldo. La colección realiza escrituras y eliminaciones.
2. Comprueba `base_url` (por defecto `http://127.0.0.1:8000`). Define en un entorno privado `username_admin`, `password_admin`, `username_tecnico` y `password_tecnico`. Marca las contraseñas como sensibles y conserva sus valores solo en local.
3. Ejecuta las carpetas en orden con Collection Runner. Los scripts guardan tokens e identificadores, buscan una categoría inactiva y comprueban los códigos. Si falla la creación de registros, detén la ejecución y revisa los ID antes de eliminar.
4. Al terminar, limpia los tokens y los identificadores antes de exportar. No compartas el entorno privado.

## Credenciales de una instalación existente

Cambiar el repositorio no modifica las contraseñas del MySQL ni de los usuarios Django de tu computador. Cambia las contraseñas de las cuentas Django con `python manage.py changepassword <usuario>`. Cambia también la contraseña de la cuenta MySQL local y actualiza `DB_PASSWORD` en tu `.env` privado. Reemplaza `DJANGO_SECRET_KEY` en ese `.env` si compartiste su valor. La colección anterior contenía contraseñas en Git: las versiones previas continúan en el historial. No reutilices esas contraseñas.
