import tkinter as tk
from tkinter import messagebox

# 1. Importar la configuración de la base de datos
from src.models.base import Base, engine

# 2. IMPORTANTE: Importar los modelos para que SQLAlchemy los reconozca
# Si no se importan aquí, create_all no creará las tablas.
from src.models.alumno_model import Alumno
from src.models.carrera_model import Carrera
from src.models.calificacion_model import Calificacion

# 3. Importar la vista principal
from src.views.main_window import MainWindow

def inicializar_base_de_datos():
    """Cumple con el requisito: Inicio y conexión con la BD."""
    try:
        # Crea el archivo database.db y las tablas si no existen
        Base.metadata.create_all(bind=engine)
        return True
    except Exception as e:
        # Requisito: Mensajes de error en el control de interfaz
        print(f"Error al conectar con la base de datos: {e}")
        return False

def lanzar_app():
    # Intentar conexión
    if not inicializar_base_de_datos():
        # Mostrar error gráfico si falla la base de datos al inicio
        root_error = tk.Tk()
        root_error.withdraw()
        messagebox.showerror("Error Crítico", "No se pudo establecer conexión con la base de datos.")
        root_error.destroy()
        return

    # Iniciar Interfaz Gráfica
    root = tk.Tk()
    root.title("Sistema de Gestión Académica - EC0835")
    
    # Centrar la ventana (opcional, da puntos por 'Diseño Creativo')
    width, height = 1000, 600
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width/2) - (width/2)
    y = (screen_height/2) - (height/2)
    root.geometry(f'{width}x{height}+{int(x)}+{int(y)}')

    # Cargar la clase de la ventana principal
    app = MainWindow(root)
    
    root.mainloop()

if __name__ == "__main__":
    lanzar_app()