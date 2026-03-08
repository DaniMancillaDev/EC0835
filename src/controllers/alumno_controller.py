from pydantic import ValidationError
import csv
from src.controllers.base_controller import BaseController
from src.utils.validators import AlumnoSchema, ESTATUS_VALIDOS

class AlumnoController(BaseController):
    """Controlador que se encarga del CRUD de alumnos y reportes relacionados."""
    
    def obtener_alumnos_activos(self):
        """Pide a la BD la lista de alumnos que no han sido eliminados."""
        return self.db.obtener_alumnos_activos()

    def obtener_alumno_por_id(self, alumno_id):
        """Busca un alumno por su ID para llenar el formulario de edición."""
        return self.db.obtener_alumno_por_id(alumno_id)

    def crear_alumno(self, nombre, matricula, id_carrera, fecha_ingreso, estatus=None):
        """Valida y guarda un nuevo alumno."""
        if estatus is None:
            estatus = ESTATUS_VALIDOS[0]

        try:
            datos = AlumnoSchema(
                nombre=self._clean_text(nombre),
                matricula=self._clean_text(matricula).upper(),
                id_carrera=id_carrera,
                fecha_ingreso=fecha_ingreso,
                estatus=estatus
            )
            return self.db.agregar_alumno(datos.model_dump())
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def actualizar_alumno(self, alumno_id, nombre, matricula, id_carrera, fecha_ingreso, estatus):
        """Valida los datos editados y actualiza el registro en la BD."""
        try:
            datos = AlumnoSchema(
                nombre=self._clean_text(nombre),
                matricula=self._clean_text(matricula).upper(),
                id_carrera=id_carrera,
                fecha_ingreso=fecha_ingreso,
                estatus=estatus
            )
            diccionario_datos = datos.model_dump()
            return self.db.actualizar_alumno(alumno_id, diccionario_datos)
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def desactivar_alumno(self, alumno_id):
        """Oculta un alumno del sistema (borrado lógico)."""
        return self.db.eliminar_alumno_logico(alumno_id)

    def reporte_alumnos_por_carrera(self):
        """Obtiene cuántos alumnos hay en cada carrera para el reporte."""
        return self.db.reporte_alumnos_por_carrera()

    def exportar_alumnos_csv(self, ruta_archivo):
        """Genera un archivo CSV con la lista de todos los alumnos activos."""
        try:
            datos = self.db.obtener_alumnos_activos_completo()
            with open(ruta_archivo, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Encabezados
                writer.writerow(["ID", "Nombre", "Matrícula", "Carrera", "Fecha Ingreso", "Estatus"])
                # Filas
                for r in datos:
                    fecha_str = r.fecha_ingreso.strftime("%d/%m/%Y") if r.fecha_ingreso else ""
                    writer.writerow([r.id, r.nombre, r.matricula, r.nombre_carrera, fecha_str, r.estatus])
            return True, f"Reporte exportado correctamente en: {ruta_archivo}"
        except Exception as e:
            return False, f"Error al exportar: {str(e)}"
