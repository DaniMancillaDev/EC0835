from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
import shutil
from pathlib import Path
from src.models.base import Session, DB_FILE_PATH
from src.models.alumno_model import Alumno
from src.models.carrera_model import Carrera

class DBManager:
    def __init__(self):
        self.session_factory = Session

    def _get_session(self):
        return self.session_factory()

    def agregar_alumno(self, nombre, matricula, id_carrera):
        # Controla duplicados por matrícula (IntegrityError)
        session = self._get_session()

        try:
            nuevo = Alumno(nombre=nombre, matricula=matricula, id_carrera=id_carrera)
            session.add(nuevo)
            session.commit()
            return True, "Alumno registrado exitosamente."
        except IntegrityError:
            session.rollback()
            return False, "Error: La matrícula ya está registrada."
        except Exception as e:
            session.rollback()
            return False, f"Error inesperado: {str(e)}"
        finally:
            session.close()

    def obtener_alumno_por_id(self, alumno_id):
        session = self._get_session()
        try:
            return session.query(Alumno).filter(Alumno.id == alumno_id).first()
        finally:
            session.close()

    def obtener_alumnos_activos(self):
        # JOIN con carreras
        session = self._get_session()
        try:
            return session.query(
                Alumno.id,
                Alumno.nombre,
                Alumno.matricula,
                Carrera.nombre_carrera
            ).join(Carrera).filter(Alumno.estatus == True).all()
        finally:
            session.close()

    def actualizar_alumno(self, alumno_id, nombre, matricula, id_carrera):
        session = self._get_session()
        try:
            alumno = session.query(Alumno).filter(Alumno.id == alumno_id).first()
            if alumno:
                alumno.nombre = nombre
                alumno.matricula = matricula
                alumno.id_carrera = id_carrera
                session.commit()
                return True, "Datos actualizados correctamente."
            return False, "Alumno no encontrado."
        except IntegrityError:
            session.rollback()
            return False, "Error: La matrícula ya está registrada."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    def eliminar_alumno_logico(self, alumno_id):
        # Soft delete: cambia estatus a False
        session = self._get_session()
        try:
            alumno = session.query(Alumno).filter(Alumno.id == alumno_id).first()
            if alumno:
                alumno.estatus = False
                session.commit()
                return True, "Alumno desactivado del sistema."
            return False, "Error al identificar el registro."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    def reporte_alumnos_por_carrera(self):
        # Cuenta alumnos por carrera (GROUP BY)
        session = self._get_session()
        try:
            return session.query(
                Carrera.nombre_carrera,
                func.count(Alumno.id).label('total')
            ).join(Alumno).filter(Alumno.estatus == True).group_by(Carrera.nombre_carrera).all()
        finally:
            session.close()

    def obtener_carreras(self):
        session = self._get_session()
        try:
            return session.query(Carrera).all()
        finally:
            session.close()

    def agregar_carrera(self, nombre):
        session = self._get_session()
        try:
            nueva = Carrera(nombre_carrera=nombre)
            session.add(nueva)
            session.commit()
            return True, "Carrera registrada exitosamente."
        except IntegrityError:
            session.rollback()
            return False, "Error: La carrera ya está registrada."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    def respaldar_base_de_datos(self, destino_archivo):
        origen = Path(DB_FILE_PATH)
        destino = Path(destino_archivo)
        try:
            if not origen.exists():
                return False, "No se encontró el archivo database.db para respaldar."
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origen, destino)
            return True, f"Respaldo creado en: {destino}"
        except Exception as e:
            return False, str(e)