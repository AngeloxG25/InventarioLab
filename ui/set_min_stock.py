import customtkinter as ctk
from tkinter import messagebox
from models import obtener_productos, actualizar_stock_minimo
from main import aplicarIcono

class VentanaStockMinimo(ctk.CTkToplevel):

    def __init__(self, master, callback_actualizar):
        super().__init__(master)

        self.iconbitmap(aplicarIcono())
        self.after(200, lambda: self.iconbitmap(aplicarIcono()))

        self.title("Stock Mínimo")
        self.resizable(False, False)

        # 🎨 fondo general
        self.configure(fg_color=("#f5f5f5", "#1e1e1e"))

        # Centrar
        ancho, alto = 480, 500
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self.transient(master)
        self.grab_set()
        self.focus()

        self.callback_actualizar = callback_actualizar

        # 🧱 contenedor principal
        self.container = ctk.CTkFrame(
            self,
            corner_radius=15,
            fg_color=("#ffffff", "#2a2a2a")
        )
        self.container.pack(fill="both", expand=True, padx=15, pady=15)

        # 🔎 Buscador
        self.entry_busqueda = ctk.CTkEntry(
            self.container,
            placeholder_text="🔍 Buscar producto...",
            height=35
        )
        self.entry_busqueda.pack(pady=10, padx=20, fill="x")
        self.entry_busqueda.bind("<KeyRelease>", self.filtrar)

        # 📋 Lista elegante
        self.lista = ctk.CTkScrollableFrame(self.container)
        self.lista.pack(fill="both", expand=True, padx=20, pady=10)

        # 📦 info producto (mejor diseño)
        self.label_producto = ctk.CTkLabel(
            self.container,
            text="Selecciona un producto",
            justify="center"
        )
        self.label_producto.pack(pady=5)

        # 🔢 input mínimo
        self.entry_min = ctk.CTkEntry(
            self.container,
            placeholder_text="Stock mínimo",
            height=35
        )
        self.entry_min.pack(pady=10, padx=20, fill="x")

        # 💾 botón guardar
        self.btn = ctk.CTkButton(
            self.container,
            text="Guardar cambios",
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            height=40,
            command=self.guardar
        )
        self.btn.pack(pady=10)

        self.producto = None
        self.cargar()


    def cargar(self):
        self.todos = obtener_productos()
        self.mostrar(self.todos)
        self.lista._parent_canvas.yview_moveto(0)


    def mostrar(self, lista):
        for w in self.lista.winfo_children():
            w.destroy()

        for p in lista:
            stock_min = p[3] if len(p) > 3 else 0

            btn = ctk.CTkButton(
                self.lista,
                text=f"{p[1]}   |   Mín: {stock_min}",
                fg_color=("#e0e0e0", "#333333"),
                text_color=("#000000", "#ffffff"),
                hover_color=("#d5d5d5", "#444444"),
                corner_radius=8,
                command=lambda prod=p: self.seleccionar(prod)
            )
            btn.pack(fill="x", pady=3)


    def filtrar(self, event=None):
        txt = self.entry_busqueda.get().lower()
        filtrados = [p for p in self.todos if txt in p[1].lower()]
        self.mostrar(filtrados)
        #resetear scroll arriba
        self.lista._parent_canvas.yview_moveto(0)


    def seleccionar(self, producto):
        self.producto = producto[1]

        stock_minimo = producto[3] if len(producto) > 3 and producto[3] is not None else 0

        self.label_producto.configure(
            text=f"📦 {self.producto}\nStock mínimo actual: {stock_minimo}"
        )

        self.entry_min.delete(0, "end")
        self.entry_min.insert(0, str(stock_minimo))
        


    def guardar(self):
        if not self.producto:
            messagebox.showerror("Error", "Selecciona un producto")
            return

        valor = self.entry_min.get().strip()

        if not valor.isdigit():
            messagebox.showerror("Error", "Debe ser número válido")
            return

        valor = int(valor)

        actualizar_stock_minimo(self.producto, valor)

        messagebox.showinfo("Éxito", "Stock mínimo actualizado")

        self.callback_actualizar()
        self.limpiar_despues_guardar()

    
    def limpiar_despues_guardar(self):
        # limpiar input
        self.entry_min.delete(0, "end")

        # guardar producto actual
        nombre = self.producto

        # recargar lista
        self.cargar()

        # volver a seleccionar el mismo producto actualizado
        for p in self.todos:
            if p[1] == nombre:
                self.seleccionar(p)
                break

        # enfocar para seguir editando rápido
        self.entry_min.focus()