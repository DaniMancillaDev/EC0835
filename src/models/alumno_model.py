from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class Alumno(Base):
    __tablename__ = "alumnos"
    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    matricula = Column(String(20), unique=True, nullable=False)
    id_carrera = Column(Integer, ForeignKey('carreras.id'), nullable=False)
    estatus = Column(Boolean, default=True)  # Para borrado lógico

    carrera = relationship("Carrera", back_populates="alumnos")
    calificaciones = relationship("Calificacion", back_populates="alumno")