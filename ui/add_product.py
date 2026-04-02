import customtkinter as ctk
from tkinter import messagebox
from models import agregar_producto
from main import aplicarIcono
from tkinter import filedialog
from image_handler import guardar_imagen

class VentanaAgregarProducto(ctk.CTkToplevel):

    def __init__(self, master, callback_actualizar):
        super().__init__(master)

        self.title("Agregar Producto")
        self.iconbitmap(aplicarIcono())
        self.after(200, lambda: self.iconbitmap(aplicarIcono()))

        # fondo general
        self.configure(fg_color=("#f5f5f5", "#1e1e1e"))

        # Centrar
        ancho, alto = 420, 500
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self.transient(master)
        self.grab_set()
        self.focus()

        self.callback_actualizar = callback_actualizar

        # contenedor principal
        self.container = ctk.CTkFrame(
            self,
            corner_radius=15,
            fg_color=("#ffffff", "#2a2a2a")
        )
        self.container.pack(fill="both", expand=True, padx=15, pady=15)

        # 🏷 título
        self.label = ctk.CTkLabel(
            self.container,
            text="Nuevo Producto",
            font=("Arial", 20, "bold")
        )
        self.label.pack(pady=10)

        # 📦 nombre
        self.entry_nombre = ctk.CTkEntry(
            self.container,
            placeholder_text="Nombre del producto",
            height=35
        )
        self.entry_nombre.pack(pady=10, padx=20, fill="x")

        # cantidad
        self.entry_cantidad = ctk.CTkEntry(
            self.container,
            placeholder_text="Cantidad inicial",
            height=35
        )
        self.entry_cantidad.pack(pady=10, padx=20, fill="x")

        # 🖼 preview imagen
        self.frame_preview = ctk.CTkFrame(
            self.container,
            height=120,
            fg_color=("#f0f0f0", "#333333"),
            corner_radius=10
        )
        self.frame_preview.pack(pady=10, padx=20, fill="x")

        self.preview_label = ctk.CTkLabel(
            self.frame_preview,
            text="Sin imagen"
        )
        self.preview_label.pack(expand=True)

        # botón imagen
        self.ruta_imagen = None
        self.btn_imagen = ctk.CTkButton(
            self.container,
            text="Seleccionar imagen",
            fg_color="#3a7ebf",
            hover_color="#2c6aa0",
            command=self.seleccionar_imagen
        )
        self.btn_imagen.pack(pady=5)

        # guardar
        self.boton_guardar = ctk.CTkButton(
            self.container,
            text="Guardar producto",
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            height=40,
            command=self.guardar_producto
        )
        self.boton_guardar.pack(pady=15)



    def guardar_producto(self):
        nombre = self.entry_nombre.get().strip()
        cantidad = self.entry_cantidad.get().strip()

        # Validaciones
        if not nombre:
            messagebox.showerror("Error", "El nombre no puede estar vacío")
            return

        if not cantidad.isdigit():
            messagebox.showerror("Error", "La cantidad debe ser un número válido")
            return

        cantidad = int(cantidad)

        if cantidad < 0:
            messagebox.showerror("Error", "La cantidad no puede ser negativa")
            return

        # Confirmación
        confirmar = messagebox.askyesno(
            "Confirmar",
            f"¿Deseas agregar el producto '{nombre}' con {cantidad} unidades?"
        )

        if not confirmar:
            return

        # Guardar en BD
        try:
            ruta_guardada = guardar_imagen(self.ruta_imagen, nombre)

            agregar_producto(nombre, cantidad, ruta_guardada)
            messagebox.showinfo("Éxito", "Producto agregado correctamente")

            self.callback_actualizar()
            self.limpiar_formulario()

        except Exception as e:

            if "UNIQUE constraint" in str(e):
                messagebox.showerror("Error", "Ese producto ya existe")
            else:
                messagebox.showerror("Error", f"No se pudo guardar:\n{e}")
    
    def seleccionar_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg")]
        )

        if ruta:
            self.ruta_imagen = ruta

            # limpiar preview
            for widget in self.frame_preview.winfo_children():
                widget.destroy()

            from PIL import Image

            try:
                img = ctk.CTkImage(
                    Image.open(ruta),
                    size=(100, 100)
                )

                self.preview_label = ctk.CTkLabel(
                    self.frame_preview,
                    image=img,
                    text=""
                )
                self.preview_label.image = img

            except:
                self.preview_label = ctk.CTkLabel(
                    self.frame_preview,
                    text="Error al cargar imagen"
                )

            self.preview_label.pack(expand=True)

    def limpiar_formulario(self):
        self.entry_nombre.delete(0, "end")
        self.entry_cantidad.delete(0, "end")

        self.ruta_imagen = None

        # limpiar preview
        for widget in self.frame_preview.winfo_children():
            widget.destroy()

        self.preview_label = ctk.CTkLabel(
            self.frame_preview,
            text="Sin imagen"
        )
        self.preview_label.pack(expand=True)

        # opcional: enfocar nombre para seguir ingresando rápido
        self.entry_nombre.focus()