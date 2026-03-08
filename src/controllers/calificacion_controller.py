from pydantic import ValidationError
from src.controllers.base_controller import BaseController
from src.utils.validators import CalificacionSchema

class CalificacionController(BaseController):
    """Controlador que gestiona la asignación y visualización de notas de estudiantes."""
    
    def obtener_calificaciones(self, alumno_id: int):
        """Devuelve la lista de calificaciones del alumno indicado."""
        return self.db.obtener_calificaciones(alumno_id)

    def agregar_calificacion(self, alumno_id: int, materia: str, puntaje_txt: str):
        """Valida mediante Pydantic y guarda una calificación."""
        try:
            datos = CalificacionSchema(
                id_alumno=alumno_id,
                materia=self._clean_text(materia),
                puntaje=puntaje_txt
            )
            return self.db.agregar_calificacion(datos.id_alumno, datos.materia, datos.puntaje)
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def actualizar_calificacion(self, cal_id: int, alumno_id: int, materia: str, puntaje_txt: str):
        """Valida mediante Pydantic y actualiza una calificación."""
        try:
            datos = CalificacionSchema(
                id_alumno=alumno_id,
                materia=self._clean_text(materia),
                puntaje=puntaje_txt
            )
            return self.db.actualizar_calificacion(cal_id, datos.materia, datos.puntaje)
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def eliminar_calificacion(self, cal_id: int):
        """Elimina una calificación por su ID."""
        return self.db.eliminar_calificacion(cal_id)
