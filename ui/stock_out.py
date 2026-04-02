import customtkinter as ctk
from tkinter import messagebox
from models import obtener_productos, egresar_stock
from main import aplicarIcono

class VentanaEgresoStock(ctk.CTkToplevel):

    def __init__(self, master, callback_actualizar):
        super().__init__(master)

        self.iconbitmap(aplicarIcono())
        self.after(200, lambda: self.iconbitmap(aplicarIcono()))

        self.title("Egreso de Stock")
        self.resizable(False, False)

        # fondo
        self.configure(fg_color=("#f5f5f5", "#1e1e1e"))

        # centrar
        ancho, alto = 450, 500
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self.transient(master)
        self.grab_set()
        self.focus()
        self.lift()

        self.callback_actualizar = callback_actualizar

        # contenedor
        self.container = ctk.CTkFrame(
            self,
            corner_radius=15,
            fg_color=("#ffffff", "#2a2a2a")
        )
        self.container.pack(fill="both", expand=True, padx=15, pady=15)

        # buscador
        self.entry_busqueda = ctk.CTkEntry(
            self.container,
            placeholder_text="🔍 Buscar producto...",
            height=35
        )
        self.entry_busqueda.pack(pady=10, padx=20, fill="x")
        self.entry_busqueda.bind("<KeyRelease>", self.filtrar_productos)

        # lista
        self.lista = ctk.CTkScrollableFrame(self.container)
        self.lista.pack(fill="both", expand=True, padx=20, pady=10)

        # producto
        self.label_seleccion = ctk.CTkLabel(
            self.container,
            text="Selecciona un producto",
            font=("Arial", 14)
        )
        self.label_seleccion.pack(pady=5)

        # mensaje dinámico
        self.label_accion = ctk.CTkLabel(
            self.container,
            text="",
            text_color=("gray40", "gray70")
        )
        self.label_accion.pack(pady=(0, 5))

        # input
        self.entry_cantidad = ctk.CTkEntry(
            self.container,
            placeholder_text="Cantidad a egresar",
            height=35
        )
        self.entry_cantidad.pack(pady=10, padx=20, fill="x")
        self.entry_cantidad.bind("<KeyRelease>", self.actualizar_mensaje)

        # botón
        self.boton = ctk.CTkButton(
            self.container,
            text="Egresar stock",
            fg_color="#d32f2f",
            hover_color="#b71c1c",
            height=40,
            corner_radius=10,
            command=self.confirmar_egreso
        )
        self.boton.pack(pady=10)

        # variables
        self.producto_seleccionado = None
        self.stock_actual = 0

        self.cargar_productos()


    def cargar_productos(self):
        self.todos = obtener_productos()
        self.mostrar_productos(self.todos)
        self.lista._parent_canvas.yview_moveto(0)


    def mostrar_productos(self, productos):
        for widget in self.lista.winfo_children():
            widget.destroy()

        for p in productos:
            nombre = p[1]

            btn = ctk.CTkButton(
                self.lista,
                text=f"{nombre} (Stock: {p[2]})",
                fg_color=("#e0e0e0", "#333333"),
                text_color=("#000000", "#ffffff"),
                hover_color=("#d5d5d5", "#444444"),
                corner_radius=8,
                command=lambda prod=p: self.seleccionar_producto(prod)
            )
            btn.pack(fill="x", pady=3)


    def filtrar_productos(self, event=None):
        texto = self.entry_busqueda.get().lower()

        filtrados = [
            p for p in self.todos
            if texto in p[1].lower()
        ]

        self.mostrar_productos(filtrados)
        self.lista._parent_canvas.yview_moveto(0)


    def seleccionar_producto(self, producto):
        nombre = producto[1]
        stock = producto[2]

        self.producto_seleccionado = nombre
        self.stock_actual = stock

        self.label_seleccion.configure(
            text=f"📦 {nombre} (Stock: {stock})"
        )

        self.entry_cantidad.delete(0, "end")
        self.label_accion.configure(text="")


    def confirmar_egreso(self):
        if not self.producto_seleccionado:
            messagebox.showerror("Error", "Debes seleccionar un producto")
            return

        cantidad = self.entry_cantidad.get().strip()

        if not cantidad:
            messagebox.showerror("Error", "Debes ingresar una cantidad")
            return

        if not cantidad.isdigit():
            messagebox.showerror("Error", "La cantidad debe ser un número válido")
            return

        cantidad = int(cantidad)

        if cantidad <= 0:
            messagebox.showerror("Error", "La cantidad debe ser mayor a 0")
            return

        if cantidad > self.stock_actual:
            messagebox.showerror(
                "Stock insuficiente",
                f"No puedes egresar {cantidad} unidades.\nStock disponible: {self.stock_actual}"
            )
            return

        confirmar = messagebox.askyesno(
            "Confirmar",
            f"Se descontarán {cantidad} unidades de '{self.producto_seleccionado}'. ¿Confirmar?"
        )

        if not confirmar:
            return

        egresar_stock(self.producto_seleccionado, cantidad)

        messagebox.showinfo("Éxito", "Stock actualizado")

        self.callback_actualizar()
        self.limpiar_despues_egreso()
    
    def actualizar_mensaje(self, event=None):
        cantidad = self.entry_cantidad.get().strip()

        if self.producto_seleccionado and cantidad.isdigit():
            cantidad = int(cantidad)

            if cantidad > self.stock_actual:
                self.label_accion.configure(
                    text=f"⚠ Excede stock ({self.stock_actual})",
                    text_color="#d32f2f"
                )
            else:
                nuevo_total = self.stock_actual - cantidad

                self.label_accion.configure(
                    text=f"Actual: {self.stock_actual} - Egreso: {cantidad} = {nuevo_total}",
                    text_color="#2e7d32"
                )
        else:
            self.label_accion.configure(text="")
    
    def limpiar_despues_egreso(self):
        # limpiar input
        self.entry_cantidad.delete(0, "end")

        # limpiar mensaje
        self.label_accion.configure(text="")

        # guardar producto actual
        nombre = self.producto_seleccionado

        # recargar lista
        self.cargar_productos()

        # volver a seleccionar el producto actualizado
        for p in self.todos:
            if p[1] == nombre:
                self.seleccionar_producto(p)
                break

        # enfocar para flujo continuo
        self.entry_cantidad.focus()