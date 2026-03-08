from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from .base import Base


class Carrera(Base):
    """Tabla de carreras disponibles en el sistema."""

    __tablename__ = "carreras"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre_carrera = Column(String(100), nullable=False, unique=True)  # No pueden existir dos carreras con el mismo nombre

    # Lista de alumnos que pertenecen a esta carrera
    alumnos = relationship("Alumno", back_populates="carrera")