from pydantic import ValidationError

from src.database.db_manager import DBManager
from src.utils.validators import AlumnoSchema, CarreraSchema


class AppController:
    def __init__(self, db_manager=None):
        self.db = db_manager or DBManager()

    def _clean_text(self, value):
        # Normaliza entrada: strip y quita comillas
        if value is None:
            return ""
        s = str(value).strip()
        if len(s) >= 2 and ((s[0] == "'" and s[-1] == "'") or (s[0] == '"' and s[-1] == '"')):
            s = s[1:-1].strip()
        return s

    def _clean_pydantic_msg(self, msg):
        # Quita prefijo 'Value error,' de Pydantic
        s = str(msg).strip()
        lower = s.lower()
        if lower.startswith('value error,'):
            return s[len('value error,'):].strip()
        if lower.startswith('value error:'):
            return s[len('value error:'):].strip()
        return s

    def obtener_alumnos_activos(self):
        return self.db.obtener_alumnos_activos()

    def obtener_alumno_por_id(self, alumno_id):
        return self.db.obtener_alumno_por_id(alumno_id)

    def obtener_carreras(self):
        return self.db.obtener_carreras()

    def crear_alumno(self, nombre, matricula, id_carrera):
        try:
            nombre_limpio = self._clean_text(nombre)
            matricula_limpia = self._clean_text(matricula).upper()
            datos = AlumnoSchema(nombre=nombre_limpio, matricula=matricula_limpia, id_carrera=id_carrera)
            return self.db.agregar_alumno(datos.nombre, datos.matricula, datos.id_carrera)
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def actualizar_alumno(self, alumno_id, nombre, matricula, id_carrera):
        try:
            nombre_limpio = self._clean_text(nombre)
            matricula_limpia = self._clean_text(matricula).upper()
            datos = AlumnoSchema(nombre=nombre_limpio, matricula=matricula_limpia, id_carrera=id_carrera)
            return self.db.actualizar_alumno(alumno_id, datos.nombre, datos.matricula, datos.id_carrera)
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def desactivar_alumno(self, alumno_id):
        try:
            return self.db.eliminar_alumno_logico(alumno_id)
        except Exception as e:
            return False, str(e)

    def crear_carrera(self, nombre):
        try:
            nombre_limpio = self._clean_text(nombre)
            datos = CarreraSchema(nombre=nombre_limpio)
            return self.db.agregar_carrera(datos.nombre)
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def reporte_alumnos_por_carrera(self):
        return self.db.reporte_alumnos_por_carrera()

    def respaldar_base_de_datos(self, destino_archivo):
        return self.db.respaldar_base_de_datos(destino_archivo)