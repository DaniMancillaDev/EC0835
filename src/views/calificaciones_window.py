import tkinter as tk
from tkinter import ttk, messagebox


class CalificacionesWindow(tk.Toplevel):
    """Pantalla para administrar calificaciones de un alumno."""

    def __init__(self, master, controller, alumno_id: int, alumno_nombre: str):
        """Prepara la ventana de calificaciones con los datos del alumno."""
        super().__init__(master)
        self.controller = controller
        self.alumno_id = alumno_id

        self.title(f"Calificaciones — {alumno_nombre}")
        self.geometry("450x480")
        self.grab_set()

        self.calif_id_editando = None  # Guardará el ID de la calificación si estamos editando

        self._construir_ui(alumno_nombre)
        self._cargar_calificaciones()

    # ── Construcción de la interfaz ────────────────────────────

    def _construir_ui(self, alumno_nombre: str):
        """Arma la interfaz gráfica de la ventana."""

        tk.Label(self, text=alumno_nombre,
                 font=("Arial", 12, "bold")).pack(pady=(15, 2))
        tk.Label(self, text="Calificaciones registradas",
                 font=("Arial", 9), fg="#555").pack(pady=(0, 8))

        # ── Tabla de calificaciones ────────────────────────────
        frame_tabla = tk.Frame(self)
        frame_tabla.pack(fill="both", expand=True, padx=15, pady=5)

        self.tree = ttk.Treeview(
            frame_tabla,
            columns=("ID", "Materia", "Puntaje"),
            show="headings",
            height=8
        )
        self.tree.heading("ID", text="ID")
        self.tree.heading("Materia", text="Materia")
        self.tree.heading("Puntaje", text="Puntaje")
        self.tree.column("ID", width=40, anchor="center", stretch=False)
        self.tree.column("Materia", width=250, anchor="w")
        self.tree.column("Puntaje", width=80, anchor="center")
        self.tree.pack(fill="both", expand=True)

        # ── Formulario para agregar calificación ───────────────
        tk.Label(self, text="Nueva calificación",
                 font=("Arial", 10, "bold")).pack(pady=(10, 0))

        frame_form = tk.Frame(self)
        frame_form.pack(pady=5)

        tk.Label(frame_form, text="Materia:").grid(row=0, column=0, padx=5, sticky="w")
        self.ent_materia = tk.Entry(frame_form, width=25)
        self.ent_materia.grid(row=0, column=1, padx=5)

        tk.Label(frame_form, text="Puntaje (0-10):").grid(row=1, column=0, padx=5, sticky="w", pady=5)
        self.ent_puntaje = tk.Entry(frame_form, width=25)
        self.ent_puntaje.grid(row=1, column=1, padx=5)

        # ── Botones de acción ─────────────────────────────────
        frame_btns = tk.Frame(self)
        frame_btns.pack(pady=10)

        # Botón para agregar (o guardar edición)
        self.btn_guardar = tk.Button(
            frame_btns, text="Agregar Calificación",
            command=self._guardar_calificacion,
            bg="#27ae60", fg="white",
            font=("Arial", 10, "bold"), padx=15
        )
        self.btn_guardar.grid(row=0, column=0, padx=5)

        tk.Button(
            frame_btns, text="Editar",
            command=self._preparar_edicion,
            bg="#f39c12", fg="white",
            font=("Arial", 10, "bold"), padx=10
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            frame_btns, text="Eliminar",
            command=self._eliminar_calificacion,
            bg="#e74c3c", fg="white",
            font=("Arial", 10, "bold"), padx=10
        ).grid(row=0, column=2, padx=5)

    # ── Acciones ───────────────────────────────────────────────

    def _cargar_calificaciones(self):
        """Muestra las calificaciones guardadas en la tabla."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        for cal in self.controller.obtener_calificaciones(self.alumno_id):
            self.tree.insert("", "end", values=(cal.id, cal.materia, f"{cal.puntaje:.1f}"))

    def _preparar_edicion(self):
        """Carga los datos de la calificación seleccionada en el formulario para editarlos."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona una calificación para editar.", parent=self)
            return

        valores = self.tree.item(selected)["values"]
        self.calif_id_editando = valores[0]
        
        self.ent_materia.delete(0, tk.END)
        self.ent_materia.insert(0, valores[1])
        
        self.ent_puntaje.delete(0, tk.END)
        self.ent_puntaje.insert(0, valores[2])
        
        # Cambiar el texto del botón
        self.btn_guardar.config(text="Guardar Cambios", bg="#2980b9")

    def _guardar_calificacion(self):
        """Revisa y guarda una nueva calificación o actualiza la existente."""
        materia = self.ent_materia.get().strip()
        puntaje_txt = self.ent_puntaje.get().strip()

        if not materia or not puntaje_txt:
            messagebox.showwarning("Aviso", "Completa todos los campos.", parent=self)
            return

        if self.calif_id_editando is None:
            # Modo Agregar
            exito, msg = self.controller.agregar_calificacion(self.alumno_id, materia, puntaje_txt)
        else:
            # Modo Editar
            exito, msg = self.controller.actualizar_calificacion(self.calif_id_editando, self.alumno_id, materia, puntaje_txt)

        if exito:
            self.ent_materia.delete(0, tk.END)
            self.ent_puntaje.delete(0, tk.END)
            self.calif_id_editando = None
            self.btn_guardar.config(text="Agregar Calificación", bg="#27ae60")
            self._cargar_calificaciones()
        else:
            messagebox.showwarning("Aviso", msg, parent=self)

    def _eliminar_calificacion(self):
        """Borra la calificación elegida después de pedir confirmación."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona una calificación para eliminar.", parent=self)
            return

        cal_id = self.tree.item(selected)["values"][0]
        if messagebox.askyesno("Confirmar", "¿Eliminar esta calificación?", parent=self):
            exito, msg = self.controller.eliminar_calificacion(cal_id)
            if exito:
                self._cargar_calificaciones()
            else:
                messagebox.showerror("Error", msg, parent=self)
