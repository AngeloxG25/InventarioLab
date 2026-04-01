import pandas as pd
from database import conectar

RUTA_EXCEL = "InsumosSubCultivos.xlsx"  # mismo directorio


def importar_excel():
    df = pd.read_excel(RUTA_EXCEL)

    # 🔍 Ajusta estos nombres EXACTOS según tu Excel
    COLUMNA_NOMBRE = "Producto"
    COLUMNA_STOCK = "Stock Actual"
    COLUMNA_MIN = "Stock Minimo"

    conn = conectar()
    cursor = conn.cursor()

    for _, row in df.iterrows():
        nombre = str(row[COLUMNA_NOMBRE]).strip()

        try:
            cantidad = int(row[COLUMNA_STOCK])
        except:
            cantidad = 0

        try:
            minimo = int(row[COLUMNA_MIN])
        except:
            minimo = 5

        try:
            cursor.execute("""
                INSERT INTO productos (nombre, cantidad, stock_minimo)
                VALUES (?, ?, ?)
            """, (nombre, cantidad, minimo))

        except:
            # si ya existe → lo actualiza
            cursor.execute("""
                UPDATE productos
                SET cantidad = ?, stock_minimo = ?
                WHERE nombre = ?
            """, (cantidad, minimo, nombre))

    conn.commit()
    conn.close()

    print("Importación completada")