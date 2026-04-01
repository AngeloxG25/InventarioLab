import os
import shutil


CARPETA_DESTINO = os.path.join("assets", "productos")


def guardar_imagen(ruta_origen, nombre_producto):
    if not ruta_origen:
        return None

    if not os.path.exists(CARPETA_DESTINO):
        os.makedirs(CARPETA_DESTINO)

    extension = os.path.splitext(ruta_origen)[1]

    # limpiar nombre
    nombre_limpio = nombre_producto.replace(" ", "_").lower()

    ruta_destino = os.path.join(CARPETA_DESTINO, f"{nombre_limpio}{extension}")

    shutil.copy(ruta_origen, ruta_destino)

    return ruta_destino