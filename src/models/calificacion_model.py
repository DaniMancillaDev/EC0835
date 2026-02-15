from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class Calificacion(Base):
    __tablename__ = "calificaciones"
    id = Column(Integer, primary_key=True, autoincrement=True)
    materia = Column(String(100), nullable=False)
    puntaje = Column(Float, nullable=False)
    id_alumno = Column(Integer, ForeignKey('alumnos.id'), nullable=False)

    alumno = relationship("Alumno", back_populates="calificaciones")