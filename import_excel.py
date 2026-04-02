import pandas as pd
from database import conectar
from tkinter import filedialog, messagebox


def seleccionar_excel():
    """Abre el explorador para seleccionar archivo Excel"""
    ruta = filedialog.askopenfilename(
        title="Seleccionar archivo Excel",
        filetypes=[("Archivos Excel", "*.xlsx *.xls")]
    )
    return ruta


def importar_excel():
    """Importa datos desde Excel a la base de datos"""
    ruta_excel = seleccionar_excel()

    # Usuario cancela
    if not ruta_excel:
        messagebox.showwarning("Aviso", "No se seleccionó ningún archivo")
        return False

    try:
        df = pd.read_excel(ruta_excel)

        # Validar estructura del Excel
        columnas_requeridas = ["Producto", "Stock Actual", "Stock Minimo"]

        for col in columnas_requeridas:
            if col not in df.columns:
                raise ValueError(f"Falta la columna: {col}")

        conn = conectar()
        cursor = conn.cursor()

        insertados = 0
        actualizados = 0

        for _, row in df.iterrows():
            nombre = str(row["Producto"]).strip()

            cantidad = int(row["Stock Actual"]) if pd.notna(row["Stock Actual"]) else 0
            minimo = int(row["Stock Minimo"]) if pd.notna(row["Stock Minimo"]) else 5

            cursor.execute("SELECT id FROM productos WHERE nombre = ?", (nombre,))
            existe = cursor.fetchone()

            if existe:
                cursor.execute("""
                    UPDATE productos
                    SET cantidad = ?, stock_minimo = ?
                    WHERE nombre = ?
                """, (cantidad, minimo, nombre))
                actualizados += 1
            else:
                cursor.execute("""
                    INSERT INTO productos (nombre, cantidad, stock_minimo)
                    VALUES (?, ?, ?)
                """, (nombre, cantidad, minimo))
                insertados += 1

        conn.commit()
        conn.close()

        # Retorna éxito con info útil
        return {
            "insertados": insertados,
            "actualizados": actualizados
        }

    except Exception as e:
        messagebox.showerror("Error", f"Ocurrió un problema:\n{str(e)}")
        return False


def accion_importar():
    """Función para usar en botón (controla mensajes)"""
    resultado = importar_excel()

    if resultado:
        messagebox.showinfo(
            "Éxito",
            f"Importación completada\n\n"
            f"Productos nuevos: {resultado['insertados']}\n"
            f"Productos actualizados: {resultado['actualizados']}"
        )