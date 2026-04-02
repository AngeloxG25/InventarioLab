import customtkinter as ctk
from tkinter import messagebox
from models import obtener_productos, modificar_producto_bd
from tkinter import filedialog
from image_handler import guardar_imagen
from PIL import Image
from main import aplicarIcono
class VentanaModificarProducto(ctk.CTkToplevel):

    def __init__(self, master, callback_actualizar):
        super().__init__(master)
        # 31-03-2026

        self.configure(fg_color=("#f5f5f5", "#1e1e1e"))
        self.iconbitmap(aplicarIcono())
        self.after(200, lambda: self.iconbitmap(aplicarIcono()))

        
        self.title("Modificar Producto")
        # self.resizable(False, False)
        # Centrar en Windows
        ancho, alto = 500, 700
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self.transient(master)
        self.grab_set()
        self.focus()
        self.lift()

        self.callback_actualizar = callback_actualizar
        #31-03-2026
        self.container = ctk.CTkFrame(
            self,
            corner_radius=15,
            fg_color=("#ffffff", "#2a2a2a")
        )
        self.container.pack(fill="both", expand=True, padx=15, pady=15)

        self.btn_eliminar_producto = ctk.CTkButton(
            self.container,
            text="🗑",
            width=45,
            height=45,
            corner_radius=10,
            fg_color="#d32f2f",
            hover_color="#b71c1c",
            command=self.eliminar_producto
        )
        
        # Buscador
        self.entry_busqueda = ctk.CTkEntry(self.container, placeholder_text="Buscar producto...")
        self.entry_busqueda.pack(pady=10, padx=20, fill="x")
        self.entry_busqueda.bind("<KeyRelease>", self.filtrar)
        

        # Lista
        self.lista = ctk.CTkScrollableFrame(self.container)
        self.lista.pack(fill="both", expand=True, padx=20, pady=10,)

        self.btn_eliminar_producto.pack(pady=5)

        # Info actual
        self.label_actual = ctk.CTkLabel(self.container, text="Producto Seleccionado: ninguno")
        self.label_actual.pack(pady=5)

        # Nuevo nombre
        self.entry_nombre = ctk.CTkEntry(self.container, placeholder_text="Nuevo nombre")
        self.entry_nombre.pack(pady=5, padx=20, fill="x")

        # Nuevo stock (opcional)
        self.entry_stock = ctk.CTkEntry(self.container, placeholder_text="Nuevo stock (opcional)")
        self.entry_stock.pack(pady=5, padx=20, fill="x")

        self.frame_preview = ctk.CTkFrame(self.container)
        self.frame_preview.pack(pady=5)

        

        self.frame_botones_img = ctk.CTkFrame(self.container)
        self.frame_botones_img.pack(pady=5)
        self.producto_original = None

        self.cargar()

        self.nueva_imagen = None
        self.btn_imagen = ctk.CTkButton(self.container, text="Cambiar imagen", command=self.seleccionar_imagen)
        self.btn_imagen.pack(in_=self.frame_botones_img, side="left", padx=5)

        # Botón guardar
        self.btn = ctk.CTkButton(
            self.container,
            text="Guardar cambios",
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            corner_radius=10,
            height=40,
            command=self.guardar
        )
        self.btn.pack(pady=10)

        # Boton eliminar imagen
        self.btn_eliminar_img = ctk.CTkButton(
            self.container,
            text="Eliminar imagen",
            fg_color="red",
            command=self.eliminar_imagen
        )
        self.btn_eliminar_img.pack(in_=self.frame_botones_img, side="left", padx=5)

        

        self.preview_label = ctk.CTkLabel(self.frame_preview, text="Sin imagen")
        self.preview_label.pack()

    def cargar(self):
        self.todos = obtener_productos()
        self.mostrar(self.todos)
        self.lista._parent_canvas.yview_moveto(0)


    def mostrar(self, lista):
        for w in self.lista.winfo_children():
            w.destroy()

        for p in lista:
            btn = ctk.CTkButton(
                self.lista,
                text=f"{p[1]} (Stock: {p[2]})",
                fg_color=("#e0e0e0", "#333333"),
                text_color=("#000000", "#ffffff"),
                hover_color=("#d5d5d5", "#444444"),
                corner_radius=8,
                command=lambda prod=p: self.seleccionar(prod)
            )
            btn.pack(fill="x", pady=2)


    def filtrar(self, event=None):
        txt = self.entry_busqueda.get().lower()
        filtrados = [p for p in self.todos if txt in p[1].lower()]
        self.mostrar(filtrados)
        self.lista._parent_canvas.yview_moveto(0)


    def seleccionar(self, producto):
        self.producto_original = producto

        self.btn_eliminar_producto.configure(
            text=f"🗑 Eliminar '{producto[1]}'"
        )
        self.nueva_imagen = None
        self.eliminar_imagen_flag = False
        self.label_actual.configure(text=f"Producto Seleccionado: {producto[1]}")

        self.entry_nombre.delete(0, "end")
        self.entry_nombre.insert(0, producto[1])

        self.entry_stock.delete(0, "end")
        self.entry_stock.insert(0, str(producto[2]))

        self.imagen_actual = producto[4] if len(producto) > 4 else None

        self.btn_imagen.configure(
            fg_color="#3a7ebf",
            hover_color="#2c6aa0",
            corner_radius=8
        )

        self.btn_eliminar_img.configure(
            fg_color="#d32f2f",
            hover_color="#b71c1c",
            corner_radius=8
        )

        if self.imagen_actual:
            self.btn_imagen.configure(text="Cambiar imagen")
        else:
            self.btn_imagen.configure(text="Agregar imagen")
        
        if self.imagen_actual:
            self.btn_eliminar_img.pack(in_=self.frame_botones_img, side="left", padx=5)
        else:
            self.btn_eliminar_img.pack_forget()

        self.limpiar_preview()

        if self.imagen_actual:
            try:
                img = ctk.CTkImage(
                    Image.open(self.imagen_actual),
                    size=(60, 60)
                )

                self.preview_label = ctk.CTkLabel(self.frame_preview, image=img, text="")
                self.preview_label.image = img

            except:
                self.preview_label = ctk.CTkLabel(
                    self.frame_preview,
                    text=f"Ruta:\n{self.imagen_actual}"
                )
        else:
            self.preview_label = ctk.CTkLabel(
                self.frame_preview,
                text="Sin imagen"
            )

        self.preview_label.pack()




    def guardar(self):
        if not self.producto_original:
            messagebox.showerror("Error", "Selecciona un producto")
            return

        nuevo_nombre = self.entry_nombre.get().strip()
        nuevo_stock = self.entry_stock.get().strip()

        if not nuevo_nombre:
            messagebox.showerror("Error", "El nombre no puede estar vacío")
            return

        # validar stock opcional
        if nuevo_stock:
            if not nuevo_stock.isdigit():
                messagebox.showerror("Error", "Stock inválido")
                return
            nuevo_stock = int(nuevo_stock)
        else:
            nuevo_stock = self.producto_original[2]

        confirmar = messagebox.askyesno(
            "Confirmar",
            f"¿Guardar cambios en '{self.producto_original[1]}'?"
        )

        if not confirmar:
            return

        try:
            if self.eliminar_imagen_flag:
                imagen_final = None  # eliminar

            elif self.nueva_imagen:
                imagen_final = guardar_imagen(self.nueva_imagen, nuevo_nombre)

            else:
                imagen_final = "SIN_CAMBIO" 

            modificar_producto_bd(
                nombre_original=self.producto_original[1],
                nuevo_nombre=nuevo_nombre,
                nuevo_stock=nuevo_stock,
                nueva_imagen=imagen_final
            )

            messagebox.showinfo("Éxito", "Producto actualizado")

            self.callback_actualizar()
            self.actualizar_despues_de_guardar(nuevo_nombre)

        except Exception as e:
            if "UNIQUE constraint" in str(e):
                messagebox.showerror("Error", "Ya existe un producto con ese nombre")
            else:
                messagebox.showerror("Error", str(e))
    
    def actualizar_despues_de_guardar(self, nuevo_nombre):
        # recargar lista
        self.cargar()

        # limpiar estados
        self.nueva_imagen = None
        self.eliminar_imagen_flag = False

        # volver a seleccionar el producto actualizado
        for p in self.todos:
            if p[1] == nuevo_nombre:
                self.seleccionar(p)
                break

    def seleccionar_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg")]
        )

        if ruta:
            self.nueva_imagen = ruta

            # limpiar preview anterior
            self.limpiar_preview()

            try:
                img = ctk.CTkImage(
                    Image.open(ruta),
                    size=(100, 100)  # un poco más grande para mejor UX
                )

                self.preview_label = ctk.CTkLabel(
                    self.frame_preview,
                    image=img,
                    text=""
                )
                self.preview_label.image = img

            except Exception as e:
                self.preview_label = ctk.CTkLabel(
                    self.frame_preview,
                    text=f"No se pudo cargar la imagen"
                )

            self.preview_label.pack()

    def eliminar_imagen(self):
        if not self.producto_original:
            messagebox.showerror("Error", "Selecciona un producto primero")
            return

        confirmar = messagebox.askyesno(
            "Eliminar imagen",
            f"¿Deseas eliminar la imagen de '{self.producto_original[1]}'?"
        )

        if not confirmar:
            return

        import os
        from database import conectar

        # 📸 obtener ruta actual
        ruta_imagen = self.producto_original[4] if len(self.producto_original) > 4 else None

        # eliminar archivo físico
        try:
            if ruta_imagen and os.path.exists(ruta_imagen):
                os.remove(ruta_imagen)
        except Exception as e:
            print(f"No se pudo eliminar la imagen: {e}")

        # eliminar referencia en BD
        conn = conectar()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE productos SET imagen = NULL WHERE nombre = ?",
            (self.producto_original[1],)
        )

        conn.commit()
        conn.close()

        # actualizar UI
        self.imagen_actual = None
        self.nueva_imagen = None

        self.limpiar_preview()

        self.preview_label = ctk.CTkLabel(
            self.frame_preview,
            text="Sin imagen"
        )
        self.preview_label.pack()

        messagebox.showinfo("Éxito", "Imagen eliminada correctamente")

        self.cargar()
        self.callback_actualizar()

    def limpiar_preview(self):
        for widget in self.frame_preview.winfo_children():
            widget.destroy()
    

    def eliminar_producto(self):
        if not self.producto_original:
            messagebox.showerror("Error", "Selecciona un producto")
            return

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Seguro que deseas eliminar '{self.producto_original[1]}'?\nEsta acción no se puede deshacer."
        )

        if not confirmar:
            return

        from models import eliminar_producto, contar_uso_imagen
        import os

        ruta_imagen = self.producto_original[4] if len(self.producto_original) > 4 else None

        eliminar_producto(self.producto_original[1])

        try:
            if ruta_imagen and os.path.exists(ruta_imagen):
                if contar_uso_imagen(ruta_imagen) == 0:
                    os.remove(ruta_imagen)
        except Exception as e:
            print(f"No se pudo eliminar imagen: {e}")

        messagebox.showinfo("Éxito", "Producto eliminado")

        self.callback_actualizar()
        self.cargar()

        self.producto_original = None
        self.label_actual.configure(text="Producto Seleccionado: ninguno")
        self.entry_nombre.delete(0, "end")
        self.entry_stock.delete(0, "end")
        self.limpiar_preview()

    