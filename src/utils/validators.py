from pydantic import BaseModel, Field, validator
import re

class AlumnoSchema(BaseModel):
    nombre: str = Field(...)
    matricula: str = Field(...)  # Formato: ABC1234
    id_carrera: int = Field(...)

    @validator('nombre')
    def validar_nombre(cls, v):
        v = v.strip()
        if len(v) < 3:
            raise ValueError('El nombre debe tener al menos 3 caracteres')
        if len(v) > 100:
            raise ValueError('El nombre no debe exceder 100 caracteres')
        return v

    @validator('id_carrera')
    def validar_id_carrera(cls, v):
        if v is None or int(v) <= 0:
            raise ValueError('Debes seleccionar una carrera válida')
        return int(v)

    @validator('matricula')
    def validar_formato_matricula(cls, v):
        patron = r"^[A-Z]{3}\d{4}$"
        if not re.match(patron, v):
            raise ValueError('La matrícula debe tener formato ABC1234')
        return v

class CarreraSchema(BaseModel):
    nombre: str = Field(...)

    @validator('nombre')
    def limpiar_nombre(cls, v):
        v = v.strip()
        if len(v) < 3:
            raise ValueError('El nombre de la carrera debe tener al menos 3 caracteres')
        if len(v) > 100:
            raise ValueError('El nombre de la carrera no debe exceder 100 caracteres')
        return v