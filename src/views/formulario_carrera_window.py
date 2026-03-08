import tkinter as tk
from tkinter import messagebox


class FormularioCarreraWindow(tk.Toplevel):
    """Pantalla para guardar una nueva carrera."""

    def __init__(self, master, controller, on_guardado=None, carrera_id=None):
        """Prepara la ventana de carrera (soporta registro y edición)."""
        super().__init__(master)
        self.controller = controller
        self.on_guardado = on_guardado
        self.carrera_id = carrera_id

        self.title("Editar Carrera" if self.carrera_id else "Registrar Carrera")
        self.geometry("350x200")
        self.grab_set()

        self._construir_ui()
        if self.carrera_id:
            self._prerellenar()

    # ── Construcción de la interfaz ────────────────────────────

    def _construir_ui(self):
        """Arma el formulario de carrera."""
        tk.Label(self, text="Nombre de la carrera:",
                 font=("Arial", 10, "bold")).pack(pady=(20, 0))

        self.ent_nombre = tk.Entry(self, width=38)
        self.ent_nombre.pack(pady=10)

        texto_boton = "Guardar Cambios" if self.carrera_id else "Guardar"
        tk.Button(self, text=texto_boton, command=self._guardar,
                  bg="#2980b9", fg="white",
                  font=("Arial", 10, "bold"), pady=8).pack(pady=15)

    def _prerellenar(self):
        """Carga el nombre actual de la carrera si se está editando."""
        carrera = self.controller.db.obtener_carrera_por_id(self.carrera_id)
        if carrera:
            self.ent_nombre.insert(0, carrera.nombre_carrera)

    # ── Acción principal ───────────────────────────────────────

    def _guardar(self):
        """Avisa al sistema que guarde o actualice la carrera."""
        try:
            nombre = self.ent_nombre.get()
            if self.carrera_id:
                exito, msg = self.controller.actualizar_carrera(self.carrera_id, nombre)
            else:
                exito, msg = self.controller.crear_carrera(nombre)

            if exito:
                messagebox.showinfo("Éxito", msg)
                if self.on_guardado:
                    self.on_guardado()
                self.destroy()
            else:
                if isinstance(msg, str) and msg.startswith("AVISO:"):
                    messagebox.showwarning("Aviso", msg.replace("AVISO:", "", 1).strip())
                else:
                    messagebox.showerror("Error", msg)
        except Exception as e:
            messagebox.showerror("Error", str(e))
