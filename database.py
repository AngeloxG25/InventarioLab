import sqlite3

DB_NAME = "inventario.db"

def conectar():
    return sqlite3.connect(DB_NAME)

def crear_tabla():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT UNIQUE,
        cantidad INTEGER
    )
    """)

    conn.commit()
    conn.close()

def actualizar_tabla():
    conn = conectar()
    cursor = conn.cursor()

    try:
        cursor.execute("ALTER TABLE productos ADD COLUMN stock_minimo INTEGER DEFAULT 5")
    except:
        pass  # ya existe

    conn.commit()
    conn.close()

def actualizar_tabla_imagen():
    conn = conectar()
    cursor = conn.cursor()

    try:
        cursor.execute("ALTER TABLE productos ADD COLUMN imagen TEXT")
    except:
        pass

    conn.commit()
    conn.close()

def limpiar_base_datos(self):
    from tkinter import messagebox
    from database import conectar

    confirmar = messagebox.askyesno(
        "Confirmar",
        "¿Seguro que deseas eliminar TODOS los productos?\n\nEsta acción no se puede deshacer."
    )

    if not confirmar:
        return

    try:
        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM productos")

        conn.commit()
        conn.close()

        messagebox.showinfo("Éxito", "Base de datos limpiada correctamente")

        self.cargar_productos()

    except Exception as e:
        messagebox.showerror("Error", f"No se pudo limpiar la base de datos:\n{str(e)}")

def guardar_imagen_producto(id_producto, ruta_imagen):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE productos SET imagen = ? WHERE id = ?",
        (ruta_imagen, id_producto)
    )

    conn.commit()
    conn.close()