import pandas as pd
from database import conectar
from datetime import datetime


def exportar_excel():
    conn = conectar()

    df = pd.read_sql_query("SELECT nombre, cantidad, stock_minimo FROM productos", conn)

    conn.close()

    # Renombrar columnas (más amigable)
    df.columns = ["Producto", "Stock Actual", "Stock Mínimo"]

    # Nombre archivo con fecha
    fecha = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    nombre_archivo = f"reporte_inventario_{fecha}.xlsx"

    df.to_excel(nombre_archivo, index=False)

    return nombre_archivo