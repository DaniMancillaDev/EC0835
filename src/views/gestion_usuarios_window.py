import tkinter as tk
from tkinter import ttk, messagebox


class GestionUsuariosWindow(tk.Toplevel):
    """Pantalla para administrar usuarios (solo para admins)."""

    def __init__(self, master, controller):
        """Prepara la ventana de gestión de usuarios."""
        super().__init__(master)
        self.controller = controller

        self.title("Gestionar Usuarios")
        self.geometry("480x520")
        self.grab_set()  # Bloquea la ventana principal mientras esta está abierta

        self.var_is_admin = tk.BooleanVar(value=False)
        self.var_ver_pwd = tk.BooleanVar(value=False)

        self._construir_ui()
        self._cargar_usuarios()

    # ── Construcción de la interfaz ────────────────────────────

    def _construir_ui(self):
        """Arma la interfaz de la ventana de usuarios."""

        tk.Label(self, text="Usuarios del sistema",
                 font=("Arial", 12, "bold")).pack(pady=(15, 5))

        # ── Tabla de usuarios ──────────────────────────────────
        frame_tabla = tk.Frame(self)
        frame_tabla.pack(fill="both", expand=True, padx=15, pady=5)

        self.tree_users = ttk.Treeview(
            frame_tabla,
            columns=("ID", "Usuario", "Rol", "Estatus"),
            show="headings",
            height=7
        )
        self.tree_users.heading("ID", text="ID")
        self.tree_users.heading("Usuario", text="Usuario")
        self.tree_users.heading("Rol", text="Rol")
        self.tree_users.heading("Estatus", text="Estatus")
        self.tree_users.column("ID", width=40, anchor="center")
        self.tree_users.column("Usuario", width=180, anchor="w")
        self.tree_users.column("Rol", width=80, anchor="center")
        self.tree_users.column("Estatus", width=80, anchor="center")
        self.tree_users.pack(fill="both", expand=True)

        # ── Formulario para agregar usuario ───────────────────
        tk.Label(self, text="Nuevo usuario",
                 font=("Arial", 10, "bold")).pack(pady=(10, 0))

        frame_form = tk.Frame(self)
        frame_form.pack(pady=5)

        tk.Label(frame_form, text="Nombre:").grid(row=0, column=0, padx=5, sticky="w")
        self.ent_username = tk.Entry(frame_form, width=25)
        self.ent_username.grid(row=0, column=1, padx=5)

        tk.Label(frame_form, text="Contraseña:").grid(row=1, column=0, padx=5, sticky="w", pady=5)
        self.ent_password = tk.Entry(frame_form, width=25, show="*")
        self.ent_password.grid(row=1, column=1, padx=5)

        self.chk_ver = tk.Checkbutton(frame_form, text="Mostrar", variable=self.var_ver_pwd, 
                                      command=self._toggle_password)
        self.chk_ver.grid(row=1, column=2, padx=2)

        self.chk_admin = tk.Checkbutton(frame_form, text="Es administrador", variable=self.var_is_admin)
        self.chk_admin.grid(row=2, column=0, columnspan=3, pady=5)

        # ── Botones de acción ─────────────────────────────────
        frame_btns = tk.Frame(self)
        frame_btns.pack(pady=10)

        tk.Button(
            frame_btns, text="Agregar Usuario",
            command=self._agregar_usuario,
            bg="#27ae60", fg="white",
            font=("Arial", 10, "bold"), padx=10
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            frame_btns, text="Activar / Desactivar",
            command=self._toggle_usuario,
            bg="#e74c3c", fg="white",
            font=("Arial", 10, "bold"), padx=10
        ).grid(row=0, column=1, padx=5)

    # ── Acciones ───────────────────────────────────────────────

    def _cargar_usuarios(self):
        """Muestra los usuarios registrados en la tabla."""
        for item in self.tree_users.get_children():
            self.tree_users.delete(item)
        for u in self.controller.obtener_usuarios():
            rol = "Admin" if u.is_admin else "Usuario"
            estatus = "Activo" if u.activo else "Inactivo"
            self.tree_users.insert("", "end", values=(u.id, u.username, rol, estatus))

    def _agregar_usuario(self):
        """Registra un nuevo usuario en el sistema."""
        username = self.ent_username.get().strip()
        password = self.ent_password.get().strip()

        if not username or not password:
            messagebox.showwarning("Aviso", "Debes ingresar usuario y contraseña.", parent=self)
            return
        if len(password) < 4:
            messagebox.showwarning("Aviso", "La contraseña debe tener al menos 4 caracteres.", parent=self)
            return

        # El hashing de la contraseña ocurre dentro del controlador, no aquí
        exito, msg = self.controller.crear_usuario(username, password, self.var_is_admin.get())
        if exito:
            messagebox.showinfo("Éxito", msg, parent=self)
            self.ent_username.delete(0, tk.END)
            self.ent_password.delete(0, tk.END)
            self.var_is_admin.set(False)
            self._cargar_usuarios()
        else:
            messagebox.showerror("Error", msg, parent=self)

    def _toggle_usuario(self):
        """Cambia el estado del usuario (activo/inactivo)."""
        selected = self.tree_users.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona un usuario de la lista.", parent=self)
            return

        usuario_id = self.tree_users.item(selected)["values"][0]
        if messagebox.askyesno("Confirmar", "¿Cambiar el estado de este usuario?", parent=self):
            exito, msg = self.controller.cambiar_estado_usuario(usuario_id)
            if exito:
                messagebox.showinfo("Éxito", msg, parent=self)
                self._cargar_usuarios()
            else:
                messagebox.showerror("Error", msg, parent=self)

    def _toggle_password(self):
        """Alterna entre mostrar caracteres o asteriscos en la contraseña del formulario."""
        if self.var_ver_pwd.get():
            self.ent_password.config(show="")
        else:
            self.ent_password.config(show="*")
