from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Date
from sqlalchemy.orm import relationship
import datetime
from .base import Base
from src.utils.validators import ESTATUS_VALIDOS


class Alumno(Base):
    """Tabla de alumnos en la BD."""

    __tablename__ = "alumnos"

    id = Column(Integer, primary_key=True, autoincrement=True)  # Número único de cada alumno
    nombre = Column(String(100), nullable=False)                  # Nombre completo
    matricula = Column(String(20), unique=True, nullable=False)   # No puede repetirse
    id_carrera = Column(Integer, ForeignKey('carreras.id'), nullable=False)  # A qué carrera pertenece
    estatus = Column(String(20), default=ESTATUS_VALIDOS[0])     # Estado: Inscrito, Baja o Graduado
    fecha_ingreso = Column(Date, nullable=False, default=datetime.date.today)  # Fecha real, no texto
    activo = Column(Boolean, default=True)                        # False = eliminado del sistema

    # Conexiones con otras tablas
    carrera = relationship("Carrera", back_populates="alumnos")
    calificaciones = relationship("Calificacion", back_populates="alumno")

