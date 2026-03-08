import tkinter as tk
from tkinter import ttk, messagebox
import datetime

from src.utils.validators import ESTATUS_VALIDOS


class FormularioAlumnoWindow(tk.Toplevel):
    """Ventana para crear o modificar datos de un alumno."""

    def __init__(self, master, alumno_ctrl, carrera_ctrl, on_guardado, alumno_id=None):
        """Prepara el formulario (vacío para nuevo, lleno para editar)."""
        super().__init__(master)
        self.alumno_ctrl = alumno_ctrl
        self.carrera_ctrl = carrera_ctrl
        self.on_guardado = on_guardado
        self.alumno_id = alumno_id
        self._modo = "editar" if alumno_id else "nuevo"

        self.title("Registrar Alumno" if self._modo == "nuevo" else "Editar Alumno")
        self.geometry("400x520")
        self.grab_set()

        self._cargar_carreras()
        self._construir_ui()

        if self._modo == "editar":
            self._prellenar_datos()

    # ── Inicialización ─────────────────────────────────────────

    def _cargar_carreras(self):
        """Obtiene la lista de carreras para el menú desplegable."""
        carreras = self.carrera_ctrl.obtener_carreras()
        self._mapa_carreras = {c.nombre_carrera: c.id for c in carreras}

    def _construir_ui(self):
        """Crea los cuadros de texto y botones del formulario."""

        tk.Label(self, text="Nombre Completo:", font=("Arial", 10, "bold")).pack(pady=(20, 0))
        self.ent_nombre = tk.Entry(self, width=40)
        self.ent_nombre.pack(pady=5)

        tk.Label(self, text="Matrícula (ABC1234):", font=("Arial", 10, "bold")).pack(pady=(10, 0))
        self.ent_matricula = tk.Entry(self, width=40)
        self.ent_matricula.pack(pady=5)

        tk.Label(self, text="Carrera:", font=("Arial", 10, "bold")).pack(pady=(10, 0))
        self.combo_carrera = ttk.Combobox(
            self, values=list(self._mapa_carreras.keys()),
            state="readonly", width=37
        )
        self.combo_carrera.pack(pady=5)

        tk.Label(self, text="Fecha Ingreso (DD/MM/AAAA):", font=("Arial", 10, "bold")).pack(pady=(10, 0))
        self.ent_fecha = tk.Entry(self, width=40)
        self.ent_fecha.insert(0, datetime.date.today().strftime("%d/%m/%Y"))
        self.ent_fecha.pack(pady=5)

        tk.Label(self, text="Estatus:", font=("Arial", 10, "bold")).pack(pady=(10, 0))
        self.combo_estatus = ttk.Combobox(
            self, values=ESTATUS_VALIDOS,
            state="readonly", width=37
        )
        self.combo_estatus.set(ESTATUS_VALIDOS[0])   # "Inscrito" como estado inicial
        self.combo_estatus.pack(pady=5)

        texto_btn = "Guardar" if self._modo == "nuevo" else "Actualizar"
        tk.Button(self, text=texto_btn, command=self._guardar,
                  bg="#2980b9", fg="white", font=("Arial", 10, "bold"), pady=10).pack(pady=30)

    def _prellenar_datos(self):
        """Llena el formulario con los datos actuales del alumno."""
        alumno = self.alumno_ctrl.obtener_alumno_por_id(self.alumno_id)
        if not alumno:
            messagebox.showerror("Error", "Alumno no encontrado.")
            self.destroy()
            return

        self.ent_nombre.insert(0, alumno.nombre)
        self.ent_matricula.insert(0, alumno.matricula)
        
        # Formatear la fecha a string DD/MM/AAAA para la vista
        fecha_str = alumno.fecha_ingreso.strftime("%d/%m/%Y") if alumno.fecha_ingreso else ""
        self.ent_fecha.delete(0, tk.END)
        self.ent_fecha.insert(0, fecha_str)
        self.combo_estatus.set(alumno.estatus)

        for nombre_carrera, cid in self._mapa_carreras.items():
            if cid == alumno.id_carrera:
                self.combo_carrera.set(nombre_carrera)
                break

    # ── Acción principal ───────────────────────────────────────

    def _guardar(self):
        """Verifica y envía los datos para guardarlos en la base de datos."""
        try:
            carrera_sel = self.combo_carrera.get()
            if not carrera_sel:
                raise ValueError("Debes seleccionar una carrera.")

            id_carrera = self._mapa_carreras[carrera_sel]
            fecha_ingreso = self.ent_fecha.get()
            estatus = self.combo_estatus.get()

            if self._modo == "nuevo":
                exito, msg = self.alumno_ctrl.crear_alumno(
                    self.ent_nombre.get(), self.ent_matricula.get(),
                    id_carrera, fecha_ingreso, estatus
                )
            else:
                exito, msg = self.alumno_ctrl.actualizar_alumno(
                    self.alumno_id, self.ent_nombre.get(), self.ent_matricula.get(),
                    id_carrera, fecha_ingreso, estatus
                )

            if exito:
                messagebox.showinfo("Éxito", msg)
                self.on_guardado()   # Refrescar la tabla en MainWindow
                self.destroy()
            else:
                # Los mensajes AVISO: se muestran como advertencia, no como error
                if isinstance(msg, str) and msg.startswith("AVISO:"):
                    messagebox.showwarning("Aviso", msg.replace("AVISO:", "", 1).strip())
                else:
                    messagebox.showerror("Error", msg)

        except Exception as e:
            messagebox.showwarning("Faltan datos", str(e))
