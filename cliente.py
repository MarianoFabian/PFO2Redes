import requests


BASE_URL = "http://127.0.0.1:5000"
sesion = requests.Session()


def mostrar_respuesta(respuesta):
    try:
        datos = respuesta.json()
    except ValueError:
        print(respuesta.text)
        return

    if isinstance(datos, list):
        if not datos:
            print("No hay tareas.")
            return

        for tarea in datos:
            estado = "completada" if tarea["completada"] else "pendiente"
            print(f'{tarea["id"]}. {tarea["titulo"]} - {estado}')
            if tarea["descripcion"]:
                print(f'   {tarea["descripcion"]}')
    else:
        print(datos.get("mensaje") or datos.get("error") or datos)


def registrarse():
    usuario = input("Usuario: ")
    contrasena = input("Contraseña: ")
    respuesta = sesion.post(
        f"{BASE_URL}/registro",
        json={"usuario": usuario, "contraseña": contrasena},
    )
    mostrar_respuesta(respuesta)


def iniciar_sesion():
    usuario = input("Usuario: ")
    contrasena = input("Contraseña: ")
    respuesta = sesion.post(
        f"{BASE_URL}/login",
        json={"usuario": usuario, "contraseña": contrasena},
    )
    mostrar_respuesta(respuesta)


def ver_tareas():
    respuesta = sesion.get(f"{BASE_URL}/api/tareas")
    mostrar_respuesta(respuesta)


def crear_tarea():
    titulo = input("Titulo: ")
    descripcion = input("Descripcion: ")
    respuesta = sesion.post(
        f"{BASE_URL}/api/tareas",
        json={"titulo": titulo, "descripcion": descripcion},
    )
    mostrar_respuesta(respuesta)


def editar_tarea():
    tarea_id = input("ID de la tarea: ")
    titulo = input("Nuevo titulo: ")
    descripcion = input("Nueva descripcion: ")
    respuesta = sesion.put(
        f"{BASE_URL}/api/tareas/{tarea_id}",
        json={"titulo": titulo, "descripcion": descripcion},
    )
    mostrar_respuesta(respuesta)


def completar_tarea():
    tarea_id = input("ID de la tarea: ")
    respuesta = sesion.put(
        f"{BASE_URL}/api/tareas/{tarea_id}",
        json={"completada": True},
    )
    mostrar_respuesta(respuesta)


def eliminar_tarea():
    tarea_id = input("ID de la tarea: ")
    respuesta = sesion.delete(f"{BASE_URL}/api/tareas/{tarea_id}")
    mostrar_respuesta(respuesta)


def cerrar_sesion():
    respuesta = sesion.post(f"{BASE_URL}/logout")
    mostrar_respuesta(respuesta)


def menu():
    while True:
        print("\n--- Menu ---")
        print("1. Registrarse")
        print("2. Iniciar sesion")
        print("3. Ver tareas")
        print("4. Crear tarea")
        print("5. Editar tarea")
        print("6. Marcar tarea como completada")
        print("7. Eliminar tarea")
        print("8. Cerrar sesion")
        print("0. Salir")

        opcion = input("Opcion: ")

        if opcion == "1":
            registrarse()
        elif opcion == "2":
            iniciar_sesion()
        elif opcion == "3":
            ver_tareas()
        elif opcion == "4":
            crear_tarea()
        elif opcion == "5":
            editar_tarea()
        elif opcion == "6":
            completar_tarea()
        elif opcion == "7":
            eliminar_tarea()
        elif opcion == "8":
            cerrar_sesion()
        elif opcion == "0":
            break
        else:
            print("Opcion invalida")


if __name__ == "__main__":
    menu()
