import sqlite3
from datetime import datetime
from html import escape

from flask import Flask, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)
app.secret_key = "clave-simple-para-desarrollo"
DB_NAME = "tareas.db"


def conectar_db():
    conexion = sqlite3.connect(DB_NAME)
    conexion.row_factory = sqlite3.Row
    return conexion


def inicializar_db():
    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            titulo TEXT NOT NULL,
            descripcion TEXT,
            completada INTEGER NOT NULL DEFAULT 0,
            creada_en TEXT NOT NULL,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
        """
    )

    conexion.commit()
    conexion.close()


def usuario_logueado():
    return session.get("usuario_id")


def requiere_login():
    if not usuario_logueado():
        return jsonify({"error": "Debes iniciar sesion"}), 401
    return None


def tarea_a_diccionario(tarea):
    return {
        "id": tarea["id"],
        "titulo": tarea["titulo"],
        "descripcion": tarea["descripcion"],
        "completada": bool(tarea["completada"]),
        "creada_en": tarea["creada_en"],
    }


@app.route("/")
def inicio():
    return (
        "<h1>PFO 2 - Flask, SQLite y Tareas</h1>"
        "<p>Usa /registro, /login y /tareas para probar la aplicacion.</p>"
    )


@app.route("/registro", methods=["POST"])
def registro():
    datos = request.get_json(silent=True) or {}
    usuario = datos.get("usuario", "").strip()
    contrasena = datos.get("contraseña", datos.get("contrasena", "")).strip()

    if not usuario or not contrasena:
        return jsonify({"error": "Usuario y contraseña son obligatorios"}), 400

    password_hash = generate_password_hash(contrasena)

    conexion = conectar_db()
    try:
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO usuarios (usuario, password_hash) VALUES (?, ?)",
            (usuario, password_hash),
        )
        conexion.commit()
        conexion.close()
    except sqlite3.IntegrityError:
        conexion.close()
        return jsonify({"error": "El usuario ya existe"}), 409

    return jsonify({"mensaje": "Usuario registrado correctamente"}), 201


@app.route("/login", methods=["POST"])
def login():
    datos = request.get_json(silent=True) or {}
    usuario = datos.get("usuario", "").strip()
    contrasena = datos.get("contraseña", datos.get("contrasena", "")).strip()

    if not usuario or not contrasena:
        return jsonify({"error": "Usuario y contraseña son obligatorios"}), 400

    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE usuario = ?", (usuario,))
    usuario_db = cursor.fetchone()
    conexion.close()

    if not usuario_db or not check_password_hash(usuario_db["password_hash"], contrasena):
        return jsonify({"error": "Credenciales incorrectas"}), 401

    session["usuario_id"] = usuario_db["id"]
    session["usuario"] = usuario_db["usuario"]

    return jsonify({"mensaje": "Login correcto"})


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"mensaje": "Sesion cerrada"})


@app.route("/tareas")
def tareas_html():
    if not usuario_logueado():
        return "<h1>Acceso rechazado</h1><p>Debes iniciar sesion.</p>", 401

    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute(
        "SELECT * FROM tareas WHERE usuario_id = ? ORDER BY id DESC",
        (session["usuario_id"],),
    )
    tareas = cursor.fetchall()
    conexion.close()

    items = ""
    for tarea in tareas:
        estado = "completada" if tarea["completada"] else "pendiente"
        titulo = escape(tarea["titulo"])
        items += f"<li><strong>{titulo}</strong> - {estado}</li>"

    if not items:
        items = "<li>No tienes tareas cargadas.</li>"

    return f"""
    <h1>Bienvenido, {escape(session["usuario"])}</h1>
    <h2>Tus tareas</h2>
    <ul>{items}</ul>
    """


@app.route("/api/tareas", methods=["GET"])
def listar_tareas():
    error = requiere_login()
    if error:
        return error

    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute(
        "SELECT * FROM tareas WHERE usuario_id = ? ORDER BY id DESC",
        (session["usuario_id"],),
    )
    tareas = cursor.fetchall()
    conexion.close()

    return jsonify([tarea_a_diccionario(tarea) for tarea in tareas])


@app.route("/api/tareas", methods=["POST"])
def crear_tarea():
    error = requiere_login()
    if error:
        return error

    datos = request.get_json(silent=True) or {}
    titulo = datos.get("titulo", "").strip()
    descripcion = datos.get("descripcion", "").strip()

    if not titulo:
        return jsonify({"error": "El titulo es obligatorio"}), 400

    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute(
        """
        INSERT INTO tareas (usuario_id, titulo, descripcion, completada, creada_en)
        VALUES (?, ?, ?, 0, ?)
        """,
        (session["usuario_id"], titulo, descripcion, datetime.now().isoformat(timespec="seconds")),
    )
    conexion.commit()
    tarea_id = cursor.lastrowid
    conexion.close()

    return jsonify({"mensaje": "Tarea creada", "id": tarea_id}), 201


@app.route("/api/tareas/<int:tarea_id>", methods=["PUT"])
def editar_tarea(tarea_id):
    error = requiere_login()
    if error:
        return error

    datos = request.get_json(silent=True) or {}

    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute(
        "SELECT * FROM tareas WHERE id = ? AND usuario_id = ?",
        (tarea_id, session["usuario_id"]),
    )
    tarea = cursor.fetchone()

    if not tarea:
        conexion.close()
        return jsonify({"error": "Tarea no encontrada"}), 404

    titulo = datos.get("titulo", tarea["titulo"])
    descripcion = datos.get("descripcion", tarea["descripcion"])
    completada = datos.get("completada", bool(tarea["completada"]))

    cursor.execute(
        """
        UPDATE tareas
        SET titulo = ?, descripcion = ?, completada = ?
        WHERE id = ? AND usuario_id = ?
        """,
        (
            str(titulo).strip(),
            str(descripcion).strip(),
            1 if completada else 0,
            tarea_id,
            session["usuario_id"],
        ),
    )
    conexion.commit()
    conexion.close()

    return jsonify({"mensaje": "Tarea actualizada"})


@app.route("/api/tareas/<int:tarea_id>", methods=["DELETE"])
def eliminar_tarea(tarea_id):
    error = requiere_login()
    if error:
        return error

    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute(
        "DELETE FROM tareas WHERE id = ? AND usuario_id = ?",
        (tarea_id, session["usuario_id"]),
    )
    conexion.commit()
    eliminadas = cursor.rowcount
    conexion.close()

    if eliminadas == 0:
        return jsonify({"error": "Tarea no encontrada"}), 404

    return jsonify({"mensaje": "Tarea eliminada"})


inicializar_db()


if __name__ == "__main__":
    app.run(debug=True)
