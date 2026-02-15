from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from .base import Base

class Carrera(Base):
    __tablename__ = "carreras"
    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre_carrera = Column(String(100), nullable=False, unique=True)
    
    alumnos = relationship("Alumno", back_populates="carrera")