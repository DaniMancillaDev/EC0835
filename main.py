"""
Punto de entrada principal: Inicia la base de datos y arranca el sistema.
"""

import tkinter as tk
from tkinter import messagebox

# Configuración de la base de datos
from src.models.base import Base, engine

# Importar los modelos para que SQLAlchemy sepa qué tablas crear
from src.models.alumno_model import Alumno
from src.models.carrera_model import Carrera
from src.models.calificacion_model import Calificacion
from src.models.usuario_model import Usuario

from src.views.main_window import MainWindow
from src.views.login_window import LoginWindow
from src.database.db_manager import DBManager
from src.controllers.auth_controller import AuthController
from src.utils.ui_utils import centrar_ventana


def inicializar_base_de_datos(db_manager):
    """Crea las tablas en la BD y el primer usuario admin si no existe."""
    try:
        # Crear el archivo database.db y las tablas si todavía no existen
        Base.metadata.create_all(bind=engine)

        # Si no hay ningún usuario, crear uno por defecto — lógica en el manager
        db_manager.crear_admin_si_no_existe()

        return True
    except Exception as e:
        print(f"Error al conectar con la base de datos: {e}")
        return False


def lanzar_app():
    """Inicia el programa mostrando la pantalla de Login."""

    # Crear el manager antes de inicializar para reutilizarlo
    db_mgr = DBManager()
    auth_ctrl = AuthController(db_mgr)

    # Si la BD falla, mostrar error y no continuar
    if not inicializar_base_de_datos(db_mgr):
        root_error = tk.Tk()
        root_error.withdraw()
        messagebox.showerror("Error Crítico", "No se pudo establecer conexión con la base de datos.")
        root_error.destroy()
        return

    # Crear la ventana principal, centrarla y mantenerla oculta hasta pasar el login
    root = tk.Tk()
    root.title("Sistema de Gestión Académica - EC0835")
    centrar_ventana(root, 1000, 600)

    # Ocultar la ventana principal; solo se mostrará después del login
    root.withdraw()

    def on_login_close():
        root.destroy()

    def open_main_window(usuario):
        """Se ejecuta automáticamente cuando el login es exitoso. Recibe el usuario autenticado."""
        root.deiconify()  # Hacer visible la ventana principal
        
        def handle_logout():
            # Destruir el contenido de main_window
            for widget in root.winfo_children():
                widget.destroy()
            root.withdraw()
            
            # Recrear la ventana de Login
            login = LoginWindow(root, auth_ctrl, open_main_window)
            login.protocol("WM_DELETE_WINDOW", on_login_close)

        MainWindow(root, is_admin=usuario.is_admin, on_logout=handle_logout)  # Solo muestra controles de admin si corresponde

    # Mostrar la ventana de Login con el callback para abrir la app
    login = LoginWindow(root, auth_ctrl, open_main_window)

    # Si el usuario cierra el Login sin entrar, cerrar todo el programa
    login.protocol("WM_DELETE_WINDOW", on_login_close)

    # Iniciar el programa (este bucle mantiene la app corriendo)
    root.mainloop()


if __name__ == "__main__":
    lanzar_app()