# PFO 2 - Flask, SQLite y Tareas

Entrega simple y funcional hecha con Flask, SQLite y un cliente de consola. El servidor usa `session` para recordar al usuario luego del login y proteger el acceso a las tareas.

## Archivos principales

- `servidor.py`: servidor Flask, sesiones, base de datos y API.
- `cliente.py`: cliente de consola con menu.
- `requirements.txt`: dependencias del proyecto.
- `pruebas/`: capturas tomadas durante las pruebas.
- `docs/index.html`: documentacion estatica para GitHub Pages.
- `docs/pruebas/`: copia de las capturas para que tambien se vean en GitHub Pages.

## Instalacion

Crear entorno virtual:

```bash
python -m venv venv
```

Activar entorno virtual en Windows:

```bash
venv\Scripts\activate
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

## Ejecucion

Levantar el servidor:

```bash
python servidor.py
```

El servidor queda disponible en:

```text
http://127.0.0.1:5000
```

En otra terminal, con el entorno virtual activado, ejecutar el cliente:

```bash
python cliente.py
```

## Funcionalidades

- Registro de usuarios.
- Login con sesiones Flask.
- Logout.
- Pagina `/tareas` protegida.
- CRUD de tareas por API JSON.
- Base SQLite creada automaticamente.

## Endpoints

### `POST /registro`

Recibe:

```json
{
  "usuario": "juan",
  "contrasena": "1234"
}
```

### `POST /login`

Recibe:

```json
{
  "usuario": "juan",
  "contrasena": "1234"
}
```

### `POST /logout`

Cierra la sesion actual.

### `GET /tareas`

Requiere login. Devuelve una pagina HTML simple con bienvenida y listado de tareas.

### `GET /api/tareas`

Lista las tareas del usuario logueado.

### `POST /api/tareas`

Recibe:

```json
{
  "titulo": "Estudiar Flask",
  "descripcion": "Repasar rutas y sesiones"
}
```

### `PUT /api/tareas/<id>`

Permite editar titulo, descripcion o estado:

```json
{
  "titulo": "Estudiar Flask y SQLite",
  "descripcion": "Practicar el CRUD",
  "completada": true
}
```

### `DELETE /api/tareas/<id>`

Elimina una tarea del usuario logueado.

## Pruebas realizadas

- Registro de usuario.
- Login correcto.
- Creacion de tareas.
- Visualizacion de tareas.
- Edicion de tarea.
- Marcado de tarea completada.
- Eliminacion de tarea.
- Cierre de sesion.

## Capturas de pruebas

### 1. Registro de usuario

![Registro de usuario](pruebas/registroUser.png)

### 2. Login

![Login](pruebas/login.png)

### 3. Creacion de tarea - primera tarea

![Creacion de tarea 1](pruebas/creaciontarea1.png)

### 4. Creacion de tarea - segunda tarea

![Creacion de tarea 2](pruebas/creaciontarea2.png)

### 5. Ver todas las tareas

![Ver todas las tareas](pruebas/vertodaslastareas.png)

### 6. Editar tarea

![Editar tarea](pruebas/editartarea1.png)

### 7. Marcar tarea como terminada

![Marcar tarea como terminada](pruebas/marcartareaterminada.png)

### 8. Eliminar tarea

![Eliminar tarea](pruebas/eliminarTarea.png)

### 9. Cerrar sesion

![Cerrar sesion](pruebas/cerrarsesion.png)

## Respuestas conceptuales

### 1. Por que hashear contrasenas

Las contrasenas no se deben guardar en texto plano porque, si alguien accede a la base de datos, podria leerlas directamente. Al usar `generate_password_hash`, el sistema guarda un hash en lugar de la contrasena original. Luego, en el login, se valida con `check_password_hash`. Eso mejora la seguridad porque la contrasena real no queda expuesta en la base.

### 2. Ventajas de SQLite en este proyecto

SQLite fue una buena opcion para este trabajo porque es simple, liviano y no necesita instalar un servidor de base de datos aparte. Todo queda guardado en un solo archivo `.db`, lo que hace que el proyecto sea facil de ejecutar, probar y entregar. Para una aplicacion chica de instituto, alcanza perfectamente.

## Aclaracion sobre GitHub Pages

GitHub Pages solo publica contenido estatico como HTML, CSS e imagenes. No ejecuta Flask ni SQLite. Por eso la aplicacion web se corre de forma local con `python servidor.py`, mientras que `docs/index.html` se usa como pagina de documentacion para mostrar la entrega.
