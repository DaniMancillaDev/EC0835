from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
import shutil
from pathlib import Path
from src.models.base import Session, DB_FILE_PATH
from src.models.alumno_model import Alumno
from src.models.carrera_model import Carrera
from src.models.calificacion_model import Calificacion
from src.models.usuario_model import Usuario
from src.utils.security import hash_password, verify_password


class DBManager:
    """Gestor de base de datos: guarda, busca, edita y elimina registros."""

    def __init__(self):
        self.session_factory = Session  # Fábrica para abrir conexiones a la BD

    def _get_session(self):
        """Abre una nueva conexión a la base de datos."""
        return self.session_factory()

    # ── Alumnos ────────────────────────────────────────────────

    def agregar_alumno(self, datos: dict):
        """Guarda un nuevo alumno usando los datos provistos."""
        session = self._get_session()
        try:
            nuevo = Alumno(
                nombre=datos['nombre'],
                matricula=datos['matricula'],
                id_carrera=datos['id_carrera'],
                fecha_ingreso=datos['fecha_ingreso'],
                estatus=datos['estatus']
            )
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
        """Busca y devuelve un alumno por su número de ID."""
        session = self._get_session()
        try:
            return session.query(Alumno).filter(Alumno.id == alumno_id).first()
        finally:
            session.close()

    def obtener_alumnos_activos(self):
        """Devuelve los alumnos activos y formatea sus fechas para la tabla."""
        session = self._get_session()
        try:
            # Combinar datos de alumno y carrera (JOIN)
            resultados = session.query(
                Alumno.id,
                Alumno.nombre,
                Alumno.matricula,
                Carrera.nombre_carrera,
                Alumno.fecha_ingreso,
                Alumno.estatus
            ).join(Carrera).filter(Alumno.activo == True).all()

            # Convertir la fecha a texto para que se vea bien en la tabla
            filas_formateadas = []
            for r in resultados:
                fecha_str = r.fecha_ingreso.strftime("%d/%m/%Y") if r.fecha_ingreso else ""
                filas_formateadas.append((r.id, r.nombre, r.matricula, r.nombre_carrera, fecha_str, r.estatus))
            return filas_formateadas
        except Exception as e:
            print(f"Error al obtener alumnos activos: {e}")
            return []
        finally:
            session.close()

    def actualizar_alumno(self, alumno_id, datos: dict):
        """Busca al alumno por ID y actualiza sus datos con los del diccionario."""
        session = self._get_session()
        try:
            alumno = session.query(Alumno).filter(Alumno.id == alumno_id).first()
            if alumno:
                alumno.nombre = datos['nombre']
                alumno.matricula = datos['matricula']
                alumno.id_carrera = datos['id_carrera']
                alumno.fecha_ingreso = datos['fecha_ingreso']
                alumno.estatus = datos['estatus']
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
        """Oculta al alumno del sistema sin borrarlo físicamente."""
        session = self._get_session()
        try:
            alumno = session.query(Alumno).filter(Alumno.id == alumno_id).first()
            if alumno:
                alumno.activo = False  # El registro sigue existiendo, solo se oculta
                session.commit()
                return True, "Alumno desactivado del sistema."
            return False, "Error al identificar el registro."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    # ── Reportes ───────────────────────────────────────────────

    def reporte_alumnos_por_carrera(self):
        """Cuenta cuántos alumnos activos hay en cada carrera y los devuelve agrupados."""
        session = self._get_session()
        try:
            return session.query(
                Carrera.nombre_carrera,
                func.count(Alumno.id).label('total')
            ).join(Alumno).filter(Alumno.activo == True).group_by(Carrera.nombre_carrera).all()
        finally:
            session.close()

    def obtener_alumnos_activos_completo(self):
        """Busca todos los datos de alumnos activos para exportación."""
        session = self._get_session()
        try:
            return session.query(
                Alumno.id,
                Alumno.nombre,
                Alumno.matricula,
                Carrera.nombre_carrera,
                Alumno.fecha_ingreso,
                Alumno.estatus
            ).join(Carrera).filter(Alumno.activo == True).all()
        finally:
            session.close()

    # ── Carreras ───────────────────────────────────────────────

    def obtener_carreras(self):
        """Devuelve todas las carreras guardadas en la BD."""
        session = self._get_session()
        try:
            return session.query(Carrera).all()
        finally:
            session.close()

    def obtener_carrera_por_id(self, carrera_id):
        """Busca una carrera por su ID."""
        session = self._get_session()
        try:
            return session.query(Carrera).filter(Carrera.id == carrera_id).first()
        finally:
            session.close()

    def agregar_carrera(self, nombre):
        """Guarda una nueva carrera. Si ya existe con ese nombre, devuelve un error."""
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

    def actualizar_carrera(self, carrera_id, nuevo_nombre):
        """Actualiza el nombre de una carrera existente."""
        session = self._get_session()
        try:
            carrera = session.query(Carrera).filter(Carrera.id == carrera_id).first()
            if not carrera:
                return False, "Carrera no encontrada."
            carrera.nombre_carrera = nuevo_nombre
            session.commit()
            return True, "Carrera actualizada exitosamente."
        except IntegrityError:
            session.rollback()
            return False, "Error: Ya existe otra carrera con ese nombre."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    def eliminar_carrera(self, carrera_id):
        """Elimina una carrera si no tiene alumnos asociados."""
        session = self._get_session()
        try:
            carrera = session.query(Carrera).filter(Carrera.id == carrera_id).first()
            if not carrera:
                return False, "Carrera no encontrada."
            
            # Verificar si hay alumnos vinculados
            hay_alumnos = session.query(Alumno).filter(Alumno.id_carrera == carrera_id).first()
            if hay_alumnos:
                return False, "No se puede eliminar la carrera porque tiene alumnos inscritos."
            
            session.delete(carrera)
            session.commit()
            return True, "Carrera eliminada exitosamente."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    # ── Respaldo ───────────────────────────────────────────────

    def respaldar_base_de_datos(self, destino_archivo):
        """Copia el archivo database.db a la ruta elegida como respaldo."""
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

    # ── Calificaciones ─────────────────────────────────────────

    def obtener_calificaciones(self, alumno_id: int):
        """Devuelve todas las calificaciones registradas para un alumno."""
        session = self._get_session()
        try:
            return session.query(Calificacion).filter(
                Calificacion.id_alumno == alumno_id
            ).all()
        finally:
            session.close()

    def agregar_calificacion(self, alumno_id: int, materia: str, puntaje: float):
        """Registra una nueva calificación asociada al alumno indicado."""
        session = self._get_session()
        try:
            nueva = Calificacion(id_alumno=alumno_id, materia=materia, puntaje=puntaje)
            session.add(nueva)
            session.commit()
            return True, "Calificación registrada correctamente."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    def actualizar_calificacion(self, cal_id: int, materia: str, puntaje: float):
        """Actualiza la materia y el puntaje de una calificación existente."""
        session = self._get_session()
        try:
            cal = session.query(Calificacion).filter(Calificacion.id == cal_id).first()
            if not cal:
                return False, "Calificación no encontrada."
            cal.materia = materia
            cal.puntaje = puntaje
            session.commit()
            return True, "Calificación actualizada correctamente."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    def eliminar_calificacion(self, cal_id: int):
        """Elimina una calificación por su ID."""
        session = self._get_session()
        try:
            cal = session.query(Calificacion).filter(Calificacion.id == cal_id).first()
            if not cal:
                return False, "Calificación no encontrada."
            session.delete(cal)
            session.commit()
            return True, "Calificación eliminada."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    # ── Usuarios ───────────────────────────────────────────────

    def agregar_usuario(self, username: str, password_hash: str, is_admin: bool = False):
        """Guarda un nuevo usuario con su contraseña ya hasheada y su nivel de privilegio."""
        session = self._get_session()
        try:
            session.add(Usuario(username=username, password=password_hash, is_admin=is_admin))
            session.commit()
            return True, "Usuario creado correctamente."
        except IntegrityError:
            session.rollback()
            return False, "Error: El nombre de usuario ya existe."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    def obtener_usuarios(self):
        """Devuelve la lista de todos los usuarios registrados."""
        session = self._get_session()
        try:
            return session.query(Usuario).all()
        finally:
            session.close()

    def autenticar_usuario(self, username: str, password: str):
        """Verifica que el usuario exista, su contraseña sea correcta y esté activo."""
        session = self._get_session()
        try:
            usuario = session.query(Usuario).filter(
                Usuario.username == username
            ).first()

            if not usuario or not verify_password(password, usuario.password):
                return None, "Usuario o contraseña incorrectos."

            if not usuario.activo:
                return None, "Tu cuenta está desactivada. Contacta al administrador."

            return usuario, None  # ✅ Acceso concedido
        except Exception as e:
            return None, f"Fallo al validar acceso: {e}"
        finally:
            session.close()

    def crear_admin_si_no_existe(self):
        """Crea el primer usuario admin si la tabla está vacía."""
        session = self._get_session()
        try:
            if not session.query(Usuario).first():
                admin = Usuario(
                    username="admin",
                    password=hash_password("password"),
                    is_admin=True
                )
                session.add(admin)
                session.commit()
        except Exception as e:
            session.rollback()
            raise RuntimeError(f"Fallo crítico al inicializar el admin: {e}")
        finally:
            session.close()

    def toggle_usuario_activo(self, usuario_id: int):
        """Activa o desactiva un usuario. No se permite desactivar al último admin activo."""
        session = self._get_session()
        try:
            usuario = session.query(Usuario).filter(Usuario.id == usuario_id).first()
            if not usuario:
                return False, "Usuario no encontrado."

            # Si se va a desactivar, verificar que no sea el único admin activo
            if usuario.activo and usuario.is_admin:
                admins_activos = session.query(Usuario).filter(
                    Usuario.is_admin == True, Usuario.activo == True
                ).count()
                if admins_activos <= 1:
                    return False, "No puedes desactivar al único administrador activo del sistema."

            # Alternar el estado activo/inactivo
            usuario.activo = not usuario.activo
            session.commit()
            estado = "activado" if usuario.activo else "desactivado"
            return True, f"Usuario {estado} correctamente."
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

