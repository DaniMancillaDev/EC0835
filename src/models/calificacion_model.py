from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base


class Calificacion(Base):
    """Tabla que guarda las calificaciones por alumno."""

    __tablename__ = "calificaciones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    materia = Column(String(100), nullable=False)   # Nombre de la materia evaluada
    puntaje = Column(Float, nullable=False)          # Calificación numérica (ej. 8.5)

    # Relación con el alumno al que pertenece esta calificación
    id_alumno = Column(Integer, ForeignKey('alumnos.id'), nullable=False)

    # Relación inversa hacia el objeto Alumno
    alumno = relationship("Alumno", back_populates="calificaciones")

