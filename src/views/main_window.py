import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from src.controllers.alumno_controller import AlumnoController
from src.controllers.carrera_controller import CarreraController
from src.controllers.auth_controller import AuthController
from src.controllers.system_controller import SystemController
from src.controllers.calificacion_controller import CalificacionController
from src.database.db_manager import DBManager
from src.views.formulario_alumno_window import FormularioAlumnoWindow
from src.views.formulario_carrera_window import FormularioCarreraWindow
from src.views.gestion_usuarios_window import GestionUsuariosWindow
from src.views.gestion_carreras_window import GestionCarrerasWindow
from src.views.calificaciones_window import CalificacionesWindow


class MainWindow(tk.Frame):
    """Ventana principal: muestra la lista de alumnos y opciones del sistema."""

    def __init__(self, master, is_admin=False, on_logout=None):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        self.root = master                 # Para pasar a ventanas Toplevel hijas
        self.is_admin = is_admin
        self.on_logout = on_logout
        
        self.db_manager = DBManager()
        self.alumno_ctrl = AlumnoController(self.db_manager)
        self.carrera_ctrl = CarreraController(self.db_manager)
        self.system_ctrl = SystemController(self.db_manager)
        self.calif_ctrl = CalificacionController(self.db_manager)
        if self.is_admin:
            self.auth_ctrl = AuthController(self.db_manager)

        master.title("Sistema de Gestión Académica - EC0835")
        master.geometry("1000x600")
        self._construir_ui()

    def _construir_ui(self):
        """Arma la interfaz de la ventana principal."""

        # ── Encabezado ─────────────────────────────────────────
        header = tk.Frame(self, bg="#2c3e50")
        header.pack(side="top", fill="x")

        # Botón Cerrar Sesión (alineado a la derecha)
        if self.on_logout:
            btn_logout = tk.Button(header, text="Cerrar Sesión", command=self.cerrar_sesion,
                                   bg="#c0392b", fg="white", font=("Arial", 10, "bold"), padx=10)
            btn_logout.pack(side="right", padx=20, pady=10)

        # Título centrado
        tk.Label(header, text="ADMINISTRACIÓN DE ALUMNOS", fg="white", bg="#2c3e50",
                 font=("Arial", 16, "bold"), pady=10).pack()

        # ── Barra de botones (parte inferior) ──────────────────
        footer = tk.Frame(self, bd=1, relief="sunken")
        footer.pack(side="bottom", fill="x", pady=10)

        # Botón para abrir el formulario de registro de un alumno nuevo
        self.btn_nuevo = tk.Button(footer, text="Nuevo", command=self.abrir_formulario_registro,
                                   bg="#27ae60", fg="white", font=("Arial", 10, "bold"), padx=15)
        self.btn_nuevo.pack(side="left", padx=10, pady=10)

        # Botón para editar el alumno seleccionado en la tabla
        self.btn_editar = tk.Button(footer, text="Editar", command=self.abrir_formulario_edicion, padx=15)
        self.btn_editar.pack(side="left", padx=5)

        # Botón para volver a cargar los datos desde la BD
        self.btn_actualizar = tk.Button(footer, text="Refrescar", command=self.cargar_datos, padx=15)
        self.btn_actualizar.pack(side="left", padx=5)

        # Botón para ver el reporte de alumnos agrupados por carrera
        self.btn_reporte = tk.Button(footer, text="Reporte", command=self.mostrar_reporte, padx=15)
        self.btn_reporte.pack(side="left", padx=5)

        # Botón para abrir la gestión de carreras (Catálogo)
        self.btn_carrera = tk.Button(footer, text="Carreras", command=self.abrir_gestion_carreras, padx=15)
        self.btn_carrera.pack(side="left", padx=5)

        # Botón para crear una copia de seguridad de la base de datos
        self.btn_respaldo = tk.Button(footer, text="Respaldar BD", command=self.respaldar_bd, padx=15)
        self.btn_respaldo.pack(side="left", padx=5)

        # Botón para gestionar usuarios del sistema — SOLO VISIBLE PARA ADMINISTRADORES
        if self.is_admin:
            self.btn_usuarios = tk.Button(footer, text="Usuarios", command=self.abrir_gestion_usuarios,
                                          bg="#8e44ad", fg="white", padx=15)
            self.btn_usuarios.pack(side="left", padx=5)

        # Botón para desactivar (ocultar) el alumno seleccionado
        self.btn_eliminar = tk.Button(footer, text="Desactivar", command=self.eliminar_seleccionado,
                                      bg="#e74c3c", fg="white", padx=15)
        self.btn_eliminar.pack(side="right", padx=10)

        # Botón para ver y gestionar las calificaciones del alumno seleccionado
        self.btn_calificaciones = tk.Button(footer, text="Calificaciones",
                                            command=self.abrir_calificaciones,
                                            bg="#d35400", fg="white", padx=15)
        self.btn_calificaciones.pack(side="right", padx=5)

        # ── Barra de Búsqueda ──────────────────────────────────
        search_frame = tk.Frame(self)
        search_frame.pack(fill="x", padx=20, pady=(10, 0))

        tk.Label(search_frame, text="Buscar:", font=("Arial", 10, "bold")).pack(side="left", padx=(0, 5))
        self.ent_busqueda = tk.Entry(search_frame, width=40)
        self.ent_busqueda.pack(side="left", padx=5)

        self.btn_buscar = tk.Button(search_frame, text="Buscar", command=self.buscar_alumnos,
                                    bg="#2980b9", fg="white", padx=10)
        self.btn_buscar.pack(side="left", padx=5)

        self.btn_limpiar_busqueda = tk.Button(search_frame, text="Limpiar", command=self.limpiar_busqueda, padx=10)
        self.btn_limpiar_busqueda.pack(side="left", padx=5)

        # ── Estilo de la tabla ─────────────────────────────────
        style = ttk.Style()
        try:
            style.theme_use('clam')  # Tema más moderno que el predeterminado
        except Exception:
            pass
        style.configure('Treeview', rowheight=28)
        style.configure('Treeview.Heading', font=("Arial", 10, "bold"))
        style.map('Treeview', background=[('selected', '#1f6aa5')], foreground=[('selected', 'white')])

        # ── Tabla de alumnos ───────────────────────────────────
        tree_frame = tk.Frame(self)
        tree_frame.pack(fill="both", expand=True, padx=20)

        # Crear la tabla con las columnas del sistema
        self.tree = ttk.Treeview(
            tree_frame,
            columns=("ID", "Nombre", "Matrícula", "Carrera", "Fecha Ingreso", "Estatus"),
            show="headings",
            selectmode="browse"  # Solo permite seleccionar un registro a la vez
        )

        # Nombres visibles de cada columna
        self.tree.heading("ID", text="ID")
        self.tree.heading("Nombre", text="Nombre")
        self.tree.heading("Matrícula", text="Matrícula")
        self.tree.heading("Carrera", text="Carrera")
        self.tree.heading("Fecha Ingreso", text="Fecha Ingreso")
        self.tree.heading("Estatus", text="Estatus")

        # Ancho de cada columna en píxeles
        self.tree.column("ID", width=50, anchor="center", stretch=False)
        self.tree.column("Nombre", width=200, anchor="w")
        self.tree.column("Matrícula", width=100, anchor="center")
        self.tree.column("Carrera", width=200, anchor="w")
        self.tree.column("Fecha Ingreso", width=100, anchor="center")
        self.tree.column("Estatus", width=100, anchor="center")

        # Colores alternados para facilitar la lectura fila por fila
        self.tree.tag_configure('oddrow', background='#f4f6f7')
        self.tree.tag_configure('evenrow', background='white')

        # Barras de desplazamiento vertical y horizontal
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side="right", fill="y")
        self.tree.pack(side="top", fill="both", expand=True)
        hsb.pack(side="bottom", fill="x")

        # Cargar los datos al abrir la pantalla
        self.cargar_datos()

    def cerrar_sesion(self):
        """Maneja el cierre de sesión."""
        if messagebox.askyesno("Confirmar", "¿Seguro que deseas cerrar sesión?"):
            if self.on_logout:
                self.on_logout()

    # ── Formulario de alumno ──────────────────────────────

    def abrir_formulario_registro(self):
        """Abre la ventana para agregar un alumno nuevo."""
        FormularioAlumnoWindow(self.root, self.alumno_ctrl, self.carrera_ctrl, on_guardado=self.cargar_datos)

    def abrir_formulario_edicion(self):
        """Abre la ventana para editar al alumno seleccionado."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona un alumno para editar.")
            return
        alumno_id = self.tree.item(selected)['values'][0]
        FormularioAlumnoWindow(self.root, self.alumno_ctrl, self.carrera_ctrl, on_guardado=self.cargar_datos, alumno_id=alumno_id)


    # ── Tabla de datos ──────────────────────────────────────────

    def cargar_datos(self, filtro=""):
        """Recarga la lista de alumnos, aplicando un filtro de búsqueda si existe."""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        alumnos = self.alumno_ctrl.obtener_alumnos_activos()
        filtro = filtro.lower().strip()
        
        fila_visible_idx = 0
        for alu in alumnos:
            # alu tiene: (id, nombre, matricula, carrera, fecha, estatus)
            if filtro:
                nombre = str(alu[1]).lower()
                matricula = str(alu[2]).lower()
                if filtro not in nombre and filtro not in matricula:
                    continue
                    
            tag = 'evenrow' if fila_visible_idx % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=tuple(alu), tags=(tag,))
            fila_visible_idx += 1

    def buscar_alumnos(self):
        """Filtra la tabla usando el texto de la barra de búsqueda."""
        termino = self.ent_busqueda.get()
        self.cargar_datos(filtro=termino)

    def limpiar_busqueda(self):
        """Limpia la barra de búsqueda y muestra todos los registros."""
        self.ent_busqueda.delete(0, tk.END)
        self.cargar_datos()

    def eliminar_seleccionado(self):
        """Pregunta y luego desactiva al alumno seleccionado."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona un alumno para desactivar.")
            return

        item_id = self.tree.item(selected)['values'][0]
        if messagebox.askyesno("Confirmar", "¿Deseas desactivar este registro?"):
            exito, msg = self.alumno_ctrl.desactivar_alumno(item_id)
            if not exito:
                messagebox.showerror("Error", msg)
            self.cargar_datos()  # Actualizar la tabla después de desactivar

    # ── Reporte y respaldo ──────────────────────────────────────

    def mostrar_reporte(self):
        """Muestra un resumen o permite exportar el listado completo."""
        try:
            opcion = messagebox.askyesnocancel(
                "Reporte de Alumnos",
                "¿Qué desea realizar?\n\n"
                "SÍ: Ver resumen rápido (conteo por carrera).\n"
                "NO: Exportar listado completo (CSV/Excel).\n"
                "Cancelar: Cerrar esta ventana.",
                parent=self
            )

            if opcion is True:
                # Ver resumen (conteo por carrera)
                filas = self.alumno_ctrl.reporte_alumnos_por_carrera()
                if not filas:
                    messagebox.showinfo("Reporte", "Sin datos para mostrar.")
                    return
                texto = "\n".join([f"{nombre}: {total}" for nombre, total in filas])
                messagebox.showinfo("Reporte: Resumen por carrera", texto)

            elif opcion is False:
                # Exportar a archivo
                ruta = filedialog.asksaveasfilename(
                    title="Exportar listado de alumnos",
                    defaultextension=".csv",
                    filetypes=[("Archivo CSV (Excel)", "*.csv"), ("Todos los archivos", "*")],
                    initialfile="reporte_alumnos.csv"
                )
                if ruta:
                    exito, msg = self.alumno_ctrl.exportar_alumnos_csv(ruta)
                    if exito:
                        messagebox.showinfo("Éxito", msg)
                    else:
                        messagebox.showerror("Error", msg)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def respaldar_bd(self):
        """Abre un diálogo para guardar una copia de la base de datos."""
        ruta = filedialog.asksaveasfilename(
            title="Guardar respaldo de BD",
            defaultextension=".db",
            filetypes=[("Base de datos", "*.db"), ("Todos los archivos", "*")],
            initialfile="database_backup.db"
        )
        if not ruta:
            return  # El usuario canceló el diálogo
        exito, msg = self.system_ctrl.respaldar_base_de_datos(ruta)
        if exito:
            messagebox.showinfo("Respaldo", msg)
        else:
            messagebox.showerror("Error", msg)

    # ── Gestión de Carreras ──────────────────────────────

    def abrir_gestion_carreras(self):
        """Abre la ventana para administrar el catálogo de carreras."""
        GestionCarrerasWindow(self.root, self.carrera_ctrl, on_cambio=self.cargar_datos)

    def abrir_formulario_carrera(self):
        """Abre la ventana para crear nuevas carreras (obsoleto, usar gestión)."""
        FormularioCarreraWindow(self.root, self.carrera_ctrl)

    # ── Gestión de usuarios del sistema ────────────────────────

    def abrir_gestion_usuarios(self):
        """Abre la pantalla de administración de usuarios."""
        GestionUsuariosWindow(self.root, self.auth_ctrl)

    # ── Calificaciones ───────────────────────────────────

    def abrir_calificaciones(self):
        """Abre la ventana para ver y editar las calificaciones del alumno."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona un alumno para ver sus calificaciones.")
            return
        valores = self.tree.item(selected)["values"]
        alumno_id = valores[0]
        alumno_nombre = valores[1]
        CalificacionesWindow(self.root, self.calif_ctrl, alumno_id, alumno_nombre)
