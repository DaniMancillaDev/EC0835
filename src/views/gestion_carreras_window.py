import tkinter as tk
from tkinter import ttk, messagebox
from src.views.formulario_carrera_window import FormularioCarreraWindow

class GestionCarrerasWindow(tk.Toplevel):
    """Pantalla para administrar el catálogo de carreras académicas."""

    def __init__(self, master, controller, on_cambio=None):
        """Prepara la ventana de gestión de carreras."""
        super().__init__(master)
        self.controller = controller
        self.on_cambio = on_cambio # Callback para refrescar la main window si es necesario

        self.title("Gestionar Carreras")
        self.geometry("450x500")
        self.grab_set()

        self._construir_ui()
        self._cargar_carreras()

    def _construir_ui(self):
        """Arma la interfaz de la ventana de carreras."""
        tk.Label(self, text="Catálogo de Carreras", font=("Arial", 12, "bold")).pack(pady=(15, 10))

        # ── Tabla de carreras ──────────────────────────────────
        frame_tabla = tk.Frame(self)
        frame_tabla.pack(fill="both", expand=True, padx=20, pady=5)

        self.tree = ttk.Treeview(
            frame_tabla,
            columns=("ID", "Nombre"),
            show="headings",
            height=10
        )
        self.tree.heading("ID", text="ID")
        self.tree.heading("Nombre", text="Nombre de la Carrera")
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Nombre", width=350, anchor="w")
        self.tree.pack(fill="both", expand=True)

        # ── Botones de acción ─────────────────────────────────
        frame_btns = tk.Frame(self)
        frame_btns.pack(pady=20)

        tk.Button(frame_btns, text="Nueva Carrera", command=self._nueva_carrera,
                  bg="#27ae60", fg="white", font=("Arial", 9, "bold"), padx=10).grid(row=0, column=0, padx=5)

        tk.Button(frame_btns, text="Editar", command=self._editar_carrera,
                  bg="#f39c12", fg="white", font=("Arial", 9, "bold"), padx=10).grid(row=0, column=1, padx=5)

        tk.Button(frame_btns, text="Eliminar", command=self._eliminar_carrera,
                  bg="#e74c3c", fg="white", font=("Arial", 9, "bold"), padx=10).grid(row=0, column=2, padx=5)

    def _cargar_carreras(self):
        """Muestra todas las carreras registradas en el sistema."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        for c in self.controller.obtener_carreras():
            self.tree.insert("", "end", values=(c.id, c.nombre_carrera))

    def _nueva_carrera(self):
        """Abre el formulario para crear una carrera nueva."""
        FormularioCarreraWindow(self, self.controller, on_guardado=self._actualizar_todo)

    def _editar_carrera(self):
        """Abre el formulario para editar la carrera seleccionada."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona una carrera para editar.", parent=self)
            return

        carrera_id = self.tree.item(selected)["values"][0]
        # Pasar carrera_id al formulario
        FormularioCarreraWindow(self, self.controller, on_guardado=self._actualizar_todo, carrera_id=carrera_id)

    def _eliminar_carrera(self):
        """Solicita borrar la carrera seleccionada."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona una carrera para eliminar.", parent=self)
            return

        carrera_id = self.tree.item(selected)["values"][0]
        nombre = self.tree.item(selected)["values"][1]

        if messagebox.askyesno("Confirmar", f"¿Seguro que deseas eliminar la carrera '{nombre}'?\nSolo se borrará si no hay alumnos inscritos en ella.", parent=self):
            exito, msg = self.controller.eliminar_carrera(carrera_id)
            if exito:
                messagebox.showinfo("Éxito", msg, parent=self)
                self._actualizar_todo()
            else:
                messagebox.showerror("Error", msg, parent=self)

    def _actualizar_todo(self):
        """Refresca esta ventana y avisa a la principal."""
        self._cargar_carreras()
        if self.on_cambio:
            self.on_cambio()
