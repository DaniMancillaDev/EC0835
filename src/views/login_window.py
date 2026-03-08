import tkinter as tk
from tkinter import messagebox

from src.utils.ui_utils import centrar_ventana


class LoginWindow(tk.Toplevel):
    """Ventana para ingresar al sistema (Login)."""

    def __init__(self, master, auth_controller, on_success):
        """Prepara la ventana de inicio de sesión."""
        super().__init__(master)
        self.master = master
        self.auth_controller = auth_controller
        self.on_success = on_success  # Qué hacer si el usuario entra correctamente

        centrar_ventana(self, 350, 280)
        self.grab_set()  # Bloquea la ventana de atrás mientras esta está abierta

        self.var_ver_pwd = tk.BooleanVar(value=False)

        # ── Pantalla de login ───────────────────────────────
        tk.Label(self, text="SISTEMA DE GESTIÓN", font=("Arial", 14, "bold")).pack(pady=(20, 10))

        tk.Label(self, text="Usuario:").pack()
        self.ent_user = tk.Entry(self, width=30)
        self.ent_user.pack(pady=5)

        tk.Label(self, text="Contraseña:").pack()
        self.ent_pwd = tk.Entry(self, width=30, show="*")  # Los asteriscos ocultan la contraseña
        self.ent_pwd.pack(pady=5)

        self.chk_ver = tk.Checkbutton(self, text="Mostrar contraseña", 
                                      variable=self.var_ver_pwd,
                                      command=self.toggle_password)
        self.chk_ver.pack()

        tk.Button(self, text="Entrar", command=self.validar_login,
                  bg="#2980b9", fg="white", font=("Arial", 10, "bold")).pack(pady=15)

    def toggle_password(self):
        """Alterna entre mostrar caracteres o asteriscos en el campo de contraseña."""
        if self.var_ver_pwd.get():
            self.ent_pwd.config(show="")
        else:
            self.ent_pwd.config(show="*")

    def validar_login(self):
        """Verifica el usuario y contraseña ingresados."""
        user = self.ent_user.get().strip()
        pwd  = self.ent_pwd.get().strip()

        if not user or not pwd:
            messagebox.showwarning("Error", "Debes ingresar usuario y contraseña.")
            return

        # El controlador se encarga de la lógica de negocio y autenticación:
        usuario, error = self.auth_controller.autenticar(user, pwd)

        if error:
            messagebox.showerror("Acceso Denegado", error)
            return

        self.destroy()              # Cerrar la pantalla de login
        self.on_success(usuario)    # Pasar el usuario autenticado a la app
