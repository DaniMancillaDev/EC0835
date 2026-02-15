import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from src.controllers.app_controller import AppController

class MainWindow:
    def __init__(self, root):
        self.root = root
        self.controller = AppController()

        self.root.title("Sistema de Gestión Académica - EC0835")
        self.root.geometry("1000x600")
        self.initComponents()

    def initComponents(self):
        header = tk.Frame(self.root, bg="#2c3e50")
        header.pack(side="top", fill="x")
        tk.Label(header, text="ADMINISTRACIÓN DE ALUMNOS", fg="white", bg="#2c3e50", font=("Arial", 16, "bold"), pady=10).pack()

        footer = tk.Frame(self.root, bd=1, relief="sunken")
        footer.pack(side="bottom", fill="x", pady=10)

        self.btn_nuevo = tk.Button(footer, text="Nuevo", command=self.abrir_formulario_registro, bg="#27ae60", fg="white", font=("Arial", 10, "bold"), padx=15)
        self.btn_nuevo.pack(side="left", padx=10, pady=10)

        self.btn_editar = tk.Button(footer, text="Editar", command=self.abrir_formulario_edicion, padx=15)
        self.btn_editar.pack(side="left", padx=5)

        self.btn_actualizar = tk.Button(footer, text="Refrescar", command=self.cargar_datos, padx=15)
        self.btn_actualizar.pack(side="left", padx=5)

        self.btn_reporte = tk.Button(footer, text="Reporte", command=self.mostrar_reporte, padx=15)
        self.btn_reporte.pack(side="left", padx=5)

        self.btn_carrera = tk.Button(footer, text="Nueva Carrera", command=self.abrir_formulario_carrera, padx=15)
        self.btn_carrera.pack(side="left", padx=5)

        self.btn_respaldo = tk.Button(footer, text="Respaldar BD", command=self.respaldar_bd, padx=15)
        self.btn_respaldo.pack(side="left", padx=5)

        self.btn_eliminar = tk.Button(footer, text="Desactivar", command=self.eliminar_seleccionado, bg="#e74c3c", fg="white", padx=15)
        self.btn_eliminar.pack(side="right", padx=10)

        style = ttk.Style()
        try:
            style.theme_use('clam')
        except Exception:
            pass
        style.configure('Treeview', rowheight=28)
        style.configure('Treeview.Heading', font=("Arial", 10, "bold"))
        style.map('Treeview', background=[('selected', '#1f6aa5')], foreground=[('selected', 'white')])

        tree_frame = tk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=20)

        self.tree = ttk.Treeview(tree_frame, columns=("ID", "Nombre", "Matrícula", "Carrera"), show="headings", selectmode="browse")

        self.tree.heading("ID", text="ID")
        self.tree.heading("Nombre", text="Nombre")
        self.tree.heading("Matrícula", text="Matrícula")
        self.tree.heading("Carrera", text="Carrera")

        self.tree.column("ID", width=70, anchor="center", stretch=False)
        self.tree.column("Nombre", width=320, anchor="w")
        self.tree.column("Matrícula", width=140, anchor="center")
        self.tree.column("Carrera", width=280, anchor="w")

        self.tree.tag_configure('oddrow', background='#f4f6f7')
        self.tree.tag_configure('evenrow', background='white')

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side="right", fill="y")
        self.tree.pack(side="top", fill="both", expand=True)
        hsb.pack(side="bottom", fill="x")

        self.cargar_datos()

    def _abrir_formulario(self, modo, alumno_id=None):
        self.ventana_reg = tk.Toplevel(self.root)
        self.ventana_reg.title("Alumno")
        self.ventana_reg.geometry("400x420")
        self.ventana_reg.grab_set()

        self._form_modo = modo
        self._form_alumno_id = alumno_id

        tk.Label(self.ventana_reg, text="Nombre Completo:", font=("Arial", 10, "bold")).pack(pady=(20,0))
        self.ent_nombre = tk.Entry(self.ventana_reg, width=40)
        self.ent_nombre.pack(pady=5)

        tk.Label(self.ventana_reg, text="Matrícula (ABC1234):", font=("Arial", 10, "bold")).pack(pady=(10,0))
        self.ent_matricula = tk.Entry(self.ventana_reg, width=40)
        self.ent_matricula.pack(pady=5)

        tk.Label(self.ventana_reg, text="Carrera:", font=("Arial", 10, "bold")).pack(pady=(10,0))
        self._refrescar_carreras()
        self.combo_carrera = ttk.Combobox(self.ventana_reg, values=list(self.nombres_carreras.keys()), state="readonly", width=37)
        self.combo_carrera.pack(pady=5)

        if modo == "editar" and alumno_id is not None:
            alumno = self.controller.obtener_alumno_por_id(alumno_id)
            if alumno is None:
                messagebox.showerror("Error", "Alumno no encontrado.")
                self.ventana_reg.destroy()
                return
            self.ent_nombre.insert(0, alumno.nombre)
            self.ent_matricula.insert(0, alumno.matricula)
            for nombre_carrera, cid in self.nombres_carreras.items():
                if cid == alumno.id_carrera:
                    self.combo_carrera.set(nombre_carrera)
                    break

        texto_btn = "Guardar" if modo == "nuevo" else "Actualizar"
        tk.Button(self.ventana_reg, text=texto_btn, command=self.guardar_alumno, bg="#2980b9", fg="white", font=("Arial", 10, "bold"), pady=10).pack(pady=30)

    def abrir_formulario_registro(self):
        self._abrir_formulario("nuevo")

    def _refrescar_carreras(self):
        carreras = self.controller.obtener_carreras()
        self.nombres_carreras = {c.nombre_carrera: c.id for c in carreras}

    def abrir_formulario_edicion(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona un alumno para editar.")
            return
        alumno_id = self.tree.item(selected)['values'][0]
        self._abrir_formulario("editar", alumno_id=alumno_id)

    def guardar_alumno(self):
        try:
            carrera_sel = self.combo_carrera.get()
            if not carrera_sel:
                raise ValueError("Debes seleccionar una carrera.")

            id_carrera = self.nombres_carreras[carrera_sel]

            if self._form_modo == "nuevo":
                exito, msg = self.controller.crear_alumno(
                    self.ent_nombre.get(),
                    self.ent_matricula.get(),
                    id_carrera
                )
            else:
                exito, msg = self.controller.actualizar_alumno(
                    self._form_alumno_id,
                    self.ent_nombre.get(),
                    self.ent_matricula.get(),
                    id_carrera
                )

            if exito:
                messagebox.showinfo("Éxito", msg)
                self.ventana_reg.destroy()
                self.cargar_datos()
            else:
                if isinstance(msg, str) and msg.startswith("AVISO:"):
                    messagebox.showwarning("Aviso", msg.replace("AVISO:", "", 1).strip())
                else:
                    messagebox.showerror("Error", msg)

        except Exception as e:
            messagebox.showwarning("Faltan datos", str(e))

    def cargar_datos(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for idx, alu in enumerate(self.controller.obtener_alumnos_activos()):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=tuple(alu), tags=(tag,))

    def eliminar_seleccionado(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecciona un alumno para desactivar.")
            return

        item_id = self.tree.item(selected)['values'][0]
        if messagebox.askyesno("Confirmar", "¿Deseas desactivar este registro?"):
            exito, msg = self.controller.desactivar_alumno(item_id)
            if not exito:
                messagebox.showerror("Error", msg)
            self.cargar_datos()

    def mostrar_reporte(self):
        try:
            filas = self.controller.reporte_alumnos_por_carrera()
            if not filas:
                messagebox.showinfo("Reporte", "Sin datos para mostrar.")
                return
            texto = "\n".join([f"{nombre}: {total}" for nombre, total in filas])
            messagebox.showinfo("Reporte: Alumnos por carrera", texto)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def respaldar_bd(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar respaldo de BD",
            defaultextension=".db",
            filetypes=[("Base de datos", "*.db"), ("Todos los archivos", "*")],
            initialfile="database_backup.db"
        )
        if not ruta:
            return
        exito, msg = self.controller.respaldar_base_de_datos(ruta)
        if exito:
            messagebox.showinfo("Respaldo", msg)
        else:
            messagebox.showerror("Error", msg)

    def abrir_formulario_carrera(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Registrar Carrera")
        ventana.geometry("350x200")
        ventana.grab_set()

        tk.Label(ventana, text="Nombre de la carrera:", font=("Arial", 10, "bold")).pack(pady=(20, 0))
        ent = tk.Entry(ventana, width=38)
        ent.pack(pady=10)

        def guardar():
            try:
                exito, msg = self.controller.crear_carrera(ent.get())
                if exito:
                    messagebox.showinfo("Éxito", msg)
                    self._refrescar_carreras()
                    ventana.destroy()
                else:
                    if isinstance(msg, str) and msg.startswith("AVISO:"):
                        messagebox.showwarning("Aviso", msg.replace("AVISO:", "", 1).strip())
                    else:
                        messagebox.showerror("Error", msg)
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(ventana, text="Guardar", command=guardar, bg="#2980b9", fg="white", font=("Arial", 10, "bold"), pady=8).pack(pady=15)