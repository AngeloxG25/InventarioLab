from database import conectar

def agregar_producto(nombre, cantidad, imagen=None):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO productos (nombre, cantidad, imagen) VALUES (?, ?, ?)",
        (nombre, cantidad, imagen)
    )

    conn.commit()
    conn.close()


def obtener_productos():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM productos")
    datos = cursor.fetchall()

    conn.close()
    return datos


def ingresar_stock(nombre, cantidad):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE productos
        SET cantidad = cantidad + ?
        WHERE nombre = ?
    """, (cantidad, nombre))

    conn.commit()
    conn.close()


def egresar_stock(nombre, cantidad):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE productos
        SET cantidad = cantidad - ?
        WHERE nombre = ? AND cantidad >= ?
    """, (cantidad, nombre, cantidad))

    conn.commit()
    conn.close()

def actualizar_stock_minimo(nombre, minimo):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE productos
        SET stock_minimo = ?
        WHERE nombre = ?
    """, (minimo, nombre))

    conn.commit()
    conn.close()

def eliminar_producto(nombre):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM productos WHERE nombre = ?", (nombre,))

    conn.commit()
    conn.close()
    
def modificar_producto_bd(nombre_original, nuevo_nombre, nuevo_stock, nueva_imagen=None):
    conn = conectar()
    cursor = conn.cursor()

    if nueva_imagen == "SIN_CAMBIO":
        cursor.execute("""
            UPDATE productos
            SET nombre = ?, cantidad = ?
            WHERE nombre = ?
        """, (nuevo_nombre, nuevo_stock, nombre_original))
    else:
        cursor.execute("""
            UPDATE productos
            SET nombre = ?, cantidad = ?, imagen = ?
            WHERE nombre = ?
        """, (nuevo_nombre, nuevo_stock, nueva_imagen, nombre_original))

    conn.commit()
    conn.close()

def contar_uso_imagen(ruta):
    from database import conectar

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM productos WHERE imagen = ?",
        (ruta,)
    )

    count = cursor.fetchone()[0]

    conn.close()
    return count