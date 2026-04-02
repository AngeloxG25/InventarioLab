import customtkinter as ctk
from database import crear_tabla
from models import obtener_productos
from config import cargar_config, guardar_config
from PIL import Image
config = cargar_config()
ctk.set_appearance_mode(config.get("modo", "light"))
ctk.set_default_color_theme("dark-blue")
from database import actualizar_tabla_imagen
actualizar_tabla_imagen()
import threading
from version import VERSION

def aplicarIcono():
    import os
    ruta_icono = os.path.join("assets", "icon", "inventario.ico")
    return ruta_icono

         

class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title(f"Sistema de Inventario {VERSION}")
        #Icono v1
        try:
            self.iconbitmap(aplicarIcono())
        except:
            print("No se encontro el icono para iconbitmap")
        self.after(200, lambda: self.iconbitmap(aplicarIcono()))
        self.resizable(False, False)

        # Centrar en Windows
        ancho, alto = 600, 550
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self.bind_all("<Control-f>", lambda event: self.activar_modo_admin())

        self.admin_activado = False

        from tkinter import Menu
        menubar = Menu(self)
        self.config(menu=menubar)

        crear_tabla()

        from database import actualizar_tabla
        actualizar_tabla()

        self.label_titulo = ctk.CTkLabel(self, text="Insumos sub cultivos", font=("Arial", 24))
        self.label_titulo.pack(pady=10)

        #Filtros
        self.frame_filtros = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_filtros.pack(fill="x", padx=10)

        btn_verde = ctk.CTkButton(
            self.frame_filtros,
            text="🟢",
            width=50,
            fg_color="green",
            command=lambda: self.filtrar_color("green"),
            corner_radius=50,
            border_color="#000000",
            border_width=1
        )

        btn_amarillo = ctk.CTkButton(
            self.frame_filtros,
            text="🟡",
            width=50,
            fg_color="#fbc02d",
            command=lambda: self.filtrar_color("yellow"),
            corner_radius=50,
            border_color="#000000",
            border_width=1
        )

        btn_rojo = ctk.CTkButton(
            self.frame_filtros,
            text="🔴",
            width=50,
            fg_color="#d32f2f",
            command=lambda: self.filtrar_color("red"),
            corner_radius=50,
            border_color="#000000",
            border_width=1
        )

        btn_todos = ctk.CTkButton(
            self.frame_filtros,
            text="Todos",
            width=60,
            command=lambda: self.filtrar_color(None),
            border_color="#000000",
            border_width=1
        )

        btn_todos.pack(side="right", padx=5)
        btn_rojo.pack(side="right", padx=1)
        btn_amarillo.pack(side="right", padx=1)
        btn_verde.pack(side="right", padx=1)

        self.frame_lista = ctk.CTkScrollableFrame(
            self,
            corner_radius=10
        )
        self.frame_lista.pack(fill="both", expand=True, padx=10, pady=10)

        self.filtro_actual = None
        self.cargar_productos()

        #menú "Gestión"
        menu_gestion = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Gestión", menu=menu_gestion)

        menu_gestion.add_command(label="Agregar producto", command=self.agregar_producto)
        menu_gestion.add_command(label="Modificar producto", command=self.modificar_producto)
        menu_gestion.add_command(label="Configurar stock mínimo", command=self.configurar_minimo)

        #menú "Movimientos"
        menu_movimientos = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Movimientos", menu=menu_movimientos)

        menu_movimientos.add_command(label="Ingresar stock", command=self.ingresar_stock)
        menu_movimientos.add_command(label="Egresar stock", command=self.egresar_stock)
        

        #menú "Datos"
        self.menu_datos = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Datos", menu=self.menu_datos)

        self.menu_datos.add_command(label="Importar Excel", command=self.importar_excel_con_progreso)
        self.menu_datos.add_command(label="Exportar Excel", command=self.exportar_excel_con_progreso)
        

        menu_apariencia = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Apariencia", menu=menu_apariencia)

        menu_apariencia.add_command(label="Modo Oscuro", command=self.modo_oscuro)
        menu_apariencia.add_command(label="Modo Claro", command=self.modo_claro)

        # menú "Ayuda"
        menu_ayuda = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=menu_ayuda)

        menu_ayuda.add_command(label="Acerca de", command=self.mostrar_acerca_de)

    def cargar_productos(self):
        for widget in self.frame_lista.winfo_children():
            widget.destroy()

        productos = obtener_productos()

        def prioridad(p):
            cantidad = p[2]
            stock_min = p[3] if len(p) > 3 and p[3] is not None else 5

            if cantidad == 0:
                return 0  # 🔴 primero
            elif cantidad <= stock_min:
                return 1  # 🟡 segundo
            else:
                return 2  # 🟢 último

        productos.sort(key=prioridad)

        if not productos:
            label = ctk.CTkLabel(self.frame_lista, text="No hay productos registrados")
            label.pack(pady=20)
            return

        for p in productos:
            nombre = p[1]
            cantidad = p[2]
            stock_min = p[3] if len(p) > 3 and p[3] is not None else 5

            # definir color
            if cantidad == 0:
                color = "red"
            elif cantidad <= stock_min:
                color = "yellow"
            else:
                color = "green"

            # aplicar filtro
            if hasattr(self, "filtro_actual") and self.filtro_actual:
                if color != self.filtro_actual:
                    continue

            texto = f"{nombre} - Stock: {cantidad}"

            # fila contenedora
            fila = ctk.CTkFrame(self.frame_lista, corner_radius=10)
            fila.pack(fill="x", padx=10, pady=3)

            # indicador (columna 1)
            indicador = ctk.CTkFrame(
                fila,
                width=12,
                height=12,
                fg_color=color,
                corner_radius=10
            )
            indicador.pack(side="left", padx=(10, 10), pady=10)

            # nombre producto (columna 2)
            label_nombre = ctk.CTkLabel(
                fila,
                text=nombre,
                anchor="w",
                width=200
            )
            label_nombre.pack(side="left", padx=5)

            # stock (columna 3)
            label_stock = ctk.CTkLabel(
                fila,
                text=f"Stock: {cantidad}",
                anchor="center",
                width=100
            )
            label_stock.pack(side="left", padx=5)

            # stock min (columna 4)
            label_min = ctk.CTkLabel(
                fila,
                text=f"Mín: {stock_min}",
                anchor="center",
                width=80
            )
            label_min.pack(side="left", padx=5)

            # imagen (columna 5)
            imagen_path = p[4] if len(p) > 4 else None

            if imagen_path:
                try:
                    img = ctk.CTkImage(
                        Image.open(imagen_path),
                        size=(40, 40)
                    )
                    img_label = ctk.CTkLabel(fila, image=img, text="")
                    img_label.image = img
                except:
                    img_label = ctk.CTkLabel(fila, text="📦")
            else:
                img_label = ctk.CTkLabel(fila, text="➕")

            img_label.pack(side="right", padx=10)

            # click preview
            img_label.bind(
                "<Button-1>",
                lambda e, ruta=imagen_path, nombre=nombre, id_producto=p[0]: self.accion_imagen(ruta, nombre, id_producto)
            )

            img_label.configure(cursor="hand2")

            


    def agregar_producto(self):
        from ui.add_product import VentanaAgregarProducto
        VentanaAgregarProducto(self, self.cargar_productos)


    def ingresar_stock(self):
        from ui.stock_in import VentanaIngresoStock
        VentanaIngresoStock(self, self.cargar_productos)


    def egresar_stock(self):
        from ui.stock_out import VentanaEgresoStock
        VentanaEgresoStock(self, self.cargar_productos)

    def configurar_minimo(self):
        from ui.set_min_stock import VentanaStockMinimo
        VentanaStockMinimo(self, self.cargar_productos)

    def importar_excel(self):
        from import_excel import importar_excel

        resultado = importar_excel()

        if resultado:
            from tkinter import messagebox
            messagebox.showinfo(
                "Éxito",
                f"Importación completada\n\n"
                f"Productos nuevos: {resultado['insertados']}\n"
                f"Productos actualizados: {resultado['actualizados']}"
            )

            self.cargar_productos()

    def confirmar_salida(self):
        from tkinter import messagebox

        if messagebox.askyesno("Salir", "¿Desea cerrar el programa?"):
            self.destroy()
    
    def modificar_producto(self):
        from ui.edit_product import VentanaModificarProducto
        VentanaModificarProducto(self, self.cargar_productos)
    
    def exportar_excel(self):
        from export_excel import exportar_excel
        from tkinter import messagebox

        archivo = exportar_excel()

        messagebox.showinfo("Éxito", f"Archivo exportado:\n{archivo}")
    
    def modo_oscuro(self):
        ctk.set_appearance_mode("dark")
        config = cargar_config()
        config["modo"] = "dark"
        guardar_config(config)

    def modo_claro(self):
        ctk.set_appearance_mode("light")
        config = cargar_config()
        config["modo"] = "light"
        guardar_config(config)

    def mostrar_preview_imagen(self, ruta_imagen, nombre_producto):
        if not ruta_imagen:
            return

        ventana = ctk.CTkToplevel(self)
        ventana.title("Vista previa")

        # tamaño un poco más grande
        ancho, alto = 420, 500
        x = (ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (ventana.winfo_screenheight() // 2) - (alto // 2)

        ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        ventana.transient(self)
        ventana.grab_set()
        ventana.resizable(False, False)

        # fondo general
        ventana.configure(fg_color=("#f5f5f5", "#1e1e1e"))

        # contenedor tipo card
        container = ctk.CTkFrame(
            ventana,
            corner_radius=15,
            fg_color=("#ffffff", "#2a2a2a")
        )
        container.pack(fill="both", expand=True, padx=15, pady=15)

        # 🏷 título (nombre producto)
        label_nombre = ctk.CTkLabel(
            container,
            text=nombre_producto,
            font=("Arial", 18, "bold"),
            wraplength=350,
            justify="center"
        )
        label_nombre.pack(pady=(15, 5))

        try:
            img_pil = Image.open(ruta_imagen)
            img_pil.thumbnail((320, 320))  # mejor proporción

            img = ctk.CTkImage(img_pil, size=img_pil.size)

            # 🖼 contenedor de imagen (para centrar mejor)
            frame_img = ctk.CTkFrame(
                container,
                fg_color="transparent"
            )
            frame_img.pack(expand=True)

            label = ctk.CTkLabel(frame_img, image=img, text="")
            label.image = img
            label.pack(expand=True)

        except:
            label_error = ctk.CTkLabel(
                container,
                text="No se pudo cargar la imagen"
            )
            label_error.pack(pady=20)

        # botón cerrar elegante
        btn_cerrar = ctk.CTkButton(
            container,
            text="Cerrar",
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            corner_radius=8,
            command=ventana.destroy
        )
        btn_cerrar.pack(pady=(10, 15))

    def filtrar_color(self, color):
        self.filtro_actual = color
        self.cargar_productos()

    def exportar_excel_con_progreso(self):

        ventana = ctk.CTkToplevel(self)
        ventana.title("Exportando...")
        ventana.geometry("320x130")
        ventana.transient(self)
        ventana.grab_set()
        ventana.resizable(False, False)
        ventana.after(200, lambda: ventana.iconbitmap(aplicarIcono()))

        # centrar
        x = (ventana.winfo_screenwidth() // 2) - 160
        y = (ventana.winfo_screenheight() // 2) - 65
        ventana.geometry(f"320x130+{x}+{y}")

        ventana.configure(fg_color=("#f5f5f5", "#1e1e1e"))

        label = ctk.CTkLabel(
            ventana,
            text="Generando archivo Excel...",
            font=("Arial", 14)
        )
        label.pack(pady=(15, 5))

        progress = ctk.CTkProgressBar(ventana, mode="indeterminate")
        progress.pack(pady=10, padx=20, fill="x")

        progress.start()  # animación continua

        def tarea():
            try:
                from export_excel import exportar_excel
                archivo = exportar_excel()

                self.after(0, progress.stop)
                self.after(0, lambda: label.configure(text="Finalizando..."))

                import time
                time.sleep(0.5)

                self.after(0, ventana.destroy)

                from tkinter import messagebox
                self.after(0, lambda: messagebox.showinfo("Éxito", f"Archivo exportado:\n{archivo}"))

            except Exception as e:
                self.after(0, ventana.destroy)
                from tkinter import messagebox
                self.after(0, lambda: messagebox.showerror("Error", str(e)))

        threading.Thread(target=tarea, daemon=True).start()

    def limpiar_base_datos(self):
        from tkinter import messagebox
        from database import conectar

        confirmar = messagebox.askyesno(
            "⚠ Confirmación crítica",
            "Vas a eliminar TODOS los productos.\n\n"
            "Esta acción no se puede deshacer.\n\n"
            "¿Deseas continuar?"
        )

        if not confirmar:
            return

        try:
            conn = conectar()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM productos")

            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Éxito",
                "Base de datos reiniciada.\nYa puedes importar un Excel nuevo."
            )

            self.cargar_productos()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def activar_modo_admin(self):
        from tkinter import messagebox

        if not self.admin_activado:
            # ACTIVAR (mostrar opción)
            self.menu_datos.add_separator()

            self.menu_datos.add_command(
                label="⚠ Limpiar BD (ADMIN)",
                command=self.limpiar_base_datos
            )

            self.admin_activado = True

            messagebox.showinfo("Modo admin", "Modo administrador ACTIVADO")

        else:
            # DESACTIVAR (ocultar opción correctamente)
            try:
                total = self.menu_datos.index("end")

                for i in range(total, -1, -1):  # recorrer hacia atrás
                    label = self.menu_datos.entrycget(i, "label")

                    if label and "Limpiar BD" in label:
                        self.menu_datos.delete(i)       # elimina opción
                        self.menu_datos.delete(i - 1)   # elimina separador
                        break

            except:
                pass

            self.admin_activado = False

            messagebox.showinfo("Modo admin", "Modo administrador DESACTIVADO")

    def accion_imagen(self, ruta_imagen, nombre_producto, id_producto):

        if ruta_imagen:
            # SI TIENE IMAGEN → mostrar preview
            self.mostrar_preview_imagen(ruta_imagen, nombre_producto)

        else:
            # NO TIENE → agregar imagen
            from tkinter import filedialog, messagebox
            from database import guardar_imagen_producto

            # Mensaje previo
            confirmar = messagebox.askyesno(
                "Agregar imagen",
                f"Selecciona la imagen para el producto:\n\n{nombre_producto}\n\n¿Deseas continuar?"
            )

            if not confirmar:
                return

            file_path = filedialog.askopenfilename(
                title=f"Imagen para: {nombre_producto}",
                filetypes=[("Imágenes", "*.png *.jpg *.jpeg")]
            )

            if file_path:
                try:
                    import os
                    import shutil

                    # carpeta destino
                    carpeta_destino = "productos"

                    # crear carpeta si no existe
                    if not os.path.exists(carpeta_destino):
                        os.makedirs(carpeta_destino)

                    import time

                    extension = os.path.splitext(file_path)[1]

                    # nombre único REAL (evita sobrescribir)
                    nuevo_nombre = f"producto_{id_producto}_{int(time.time())}{extension}"

                    ruta_destino = os.path.join(carpeta_destino, nuevo_nombre)

                    # copiar imagen
                    shutil.copy(file_path, ruta_destino)

                    # guardar nueva ruta en BD
                    guardar_imagen_producto(id_producto, ruta_destino)

                    messagebox.showinfo(
                        "Éxito",
                        f"Imagen guardada correctamente en:\n{ruta_destino}"
                    )

                    self.cargar_productos()

                except Exception as e:
                    messagebox.showerror("Error", str(e))


    def importar_excel_con_progreso(self):
        import customtkinter as ctk
        import threading

        ventana = ctk.CTkToplevel(self)
        ventana.title("Importando...")
        ventana.geometry("320x130")
        ventana.transient(self)
        ventana.grab_set()
        ventana.resizable(False, False)
        ventana.after(200, lambda: ventana.iconbitmap(aplicarIcono()))

        # centrar
        x = (ventana.winfo_screenwidth() // 2) - 160
        y = (ventana.winfo_screenheight() // 2) - 65
        ventana.geometry(f"320x130+{x}+{y}")

        ventana.configure(fg_color=("#f5f5f5", "#1e1e1e"))

        label = ctk.CTkLabel(
            ventana,
            text="Importando archivo Excel...",
            font=("Arial", 14)
        )
        label.pack(pady=(15, 5))

        progress = ctk.CTkProgressBar(ventana, mode="indeterminate")
        progress.pack(pady=10, padx=20, fill="x")

        progress.start()

        def tarea():
            try:
                from import_excel import importar_excel

                resultado = importar_excel()

                def stop_progress():
                    if ventana.winfo_exists():
                        progress.stop()

                def update_label():
                    if ventana.winfo_exists():
                        label.configure(text="Finalizando...")

                def cerrar():
                    if ventana.winfo_exists():
                        ventana.destroy()

                self.after(0, stop_progress)
                self.after(0, update_label)

                import time
                time.sleep(0.5)

                self.after(0, cerrar)

                if resultado:
                    from tkinter import messagebox
                    self.after(0, lambda: messagebox.showinfo(
                        "Éxito",
                        f"Importación completada\n\n"
                        f"Productos nuevos: {resultado['insertados']}\n"
                        f"Productos actualizados: {resultado['actualizados']}"
                    ))

                    self.after(0, self.cargar_productos)

            except Exception as e:
                def cerrar_error():
                    if ventana.winfo_exists():
                        ventana.destroy()

                self.after(0, cerrar_error)

                from tkinter import messagebox
                self.after(0, lambda: messagebox.showerror("Error", str(e)))

        threading.Thread(target=tarea, daemon=True).start()
        
    def mostrar_acerca_de(self):
        import customtkinter as ctk

        ventana = ctk.CTkToplevel(self)
        ventana.title("Acerca de")
        ventana.geometry("250x150")
        ventana.resizable(False, False)
        ventana.transient(self)
        ventana.grab_set()
        ventana.after(200, lambda: ventana.iconbitmap(aplicarIcono()))

        # centrar
        x = (ventana.winfo_screenwidth() // 2) - 175
        y = (ventana.winfo_screenheight() // 2) - 125
        ventana.geometry(f"350x250+{x}+{y}")

        frame = ctk.CTkFrame(ventana, corner_radius=15)
        frame.pack(fill="both", expand=True, padx=15, pady=15)

        titulo = ctk.CTkLabel(
            frame,
            text="SubCultivos - Sistema de Inventario",
            font=("Arial", 16, "bold")
        )
        titulo.pack(pady=(15, 5))

        version = ctk.CTkLabel(
            frame,
            text="Versión: 1.0.0",
            font=("Arial", 12)
        )
        version.pack(pady=5)

        autor = ctk.CTkLabel(
            frame,
            text="Desarrollado por: DevAngelox",
            font=("Arial", 12)
        )
        autor.pack(pady=5)

        empresa = ctk.CTkLabel(
            frame,
            text="Departamento TI",
            font=("Arial", 12)
        )
        empresa.pack(pady=5)

        btn = ctk.CTkButton(
            frame,
            text="Cerrar",
            command=ventana.destroy
        )
        btn.pack(pady=(10, 15))

if __name__ == "__main__":
    app = App()
    app.mainloop()