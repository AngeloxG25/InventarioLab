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