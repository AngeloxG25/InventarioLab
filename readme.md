# 📦 InventarioLab

Sistema de gestión de inventario desarrollado en Python, enfocado en el control de insumos, movimientos de stock y administración de productos.

## 🚀 Características

- 📋 Registro de productos
- ✏️ Edición de productos
- 🖼️ Manejo de imágenes por producto
- 📥 Ingreso de stock (Stock In)
- 📤 Egreso de stock (Stock Out)
- 📊 Exportación de datos a Excel
- 🗄️ Base de datos SQLite integrada
- 🖥️ Interfaz gráfica con CustomTkinter

## 🧱 Tecnologías utilizadas

- Python 3.x
- SQLite3
- CustomTkinter
- Pillow (manejo de imágenes)

## 📁 Estructura del proyecto

InventarioLab/
│
├── assets/ # Recursos como iconos e imágenes
├── ui/ # Interfaces gráficas
├── models.py # Lógica de datos
├── database.py # Conexión a base de datos
├── image_handler.py # Manejo de imágenes
├── import_excel.py # Importación desde Excel
├── export_excel.py # Exportación a Excel
├── main.py # Punto de entrada
├── config.py # Configuración general
└── inventario.db # Base de datos (no subir en producción)


## ⚙️ Instalación

1. Clona el repositorio:

```bash
git clone https://github.com/AngeloxG25/InventarioLab.git
cd InventarioLab

2. Crea un entorno virtual:
python -m venv venv

3. Activa el entorno:
Windows:
venv\Scripts\activate

4. Instala dependencias:
pip install -r requirements.txt
Si no tienes requirements.txt puedes instalar manualmente:

5. Ejecución
python main.py

Notas importantes
No se incluyen archivos sensibles como:
Bases de datos reales (.db)
Archivos Excel (.xlsx)
Las imágenes son referenciales y pueden ser reemplazadas.

🛠️ Futuras mejoras
Autenticación de usuarios
Dashboard con métricas
Integración con APIs
Control de inventario en tiempo real

👨‍💻 Autor
Proyecto desarrollado por Angelo González.


