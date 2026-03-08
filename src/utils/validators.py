from pydantic import BaseModel, Field, field_validator
from typing import Union
import re
import datetime

# Constante de módulo: los tres estados válidos para un alumno (#11)
ESTATUS_VALIDOS = ["Inscrito", "Baja", "Graduado"]


class AlumnoSchema(BaseModel):
    """Reglas para revisar los datos de un alumno."""

    nombre: str = Field(...)
    matricula: str = Field(...)                            # Debe ser tipo ABC1234
    id_carrera: int = Field(...)
    fecha_ingreso: Union[str, datetime.date] = Field(...)  # Texto del form → el validator lo convierte a date
    estatus: str = Field(...)

    @field_validator('nombre', mode='before')
    @classmethod
    def validar_nombre(cls, v):
        """Revisa que el nombre tenga entre 3 y 100 letras."""
        v = str(v).strip()
        if len(v) < 3:
            raise ValueError('El nombre debe tener al menos 3 caracteres')
        if len(v) > 100:
            raise ValueError('El nombre no debe exceder 100 caracteres')
        return v

    @field_validator('id_carrera', mode='before')
    @classmethod
    def validar_id_carrera(cls, v):
        """Exige elegir una carrera válida."""
        if v is None or int(v) <= 0:
            raise ValueError('Debes seleccionar una carrera válida')
        return int(v)

    @field_validator('matricula', mode='before')
    @classmethod
    def validar_formato_matricula(cls, v):
        """Exige el formato ABC1234 (3 letras y 4 números)."""
        patron = r"^[A-Z]{3}\d{4}$"
        if not re.match(patron, str(v)):
            raise ValueError('La matrícula debe tener formato ABC1234')
        return v

    @field_validator('fecha_ingreso', mode='before')
    @classmethod
    def validar_formato_fecha(cls, v):
        """Revisa que la fecha sea real y tenga formato DD/MM/AAAA."""
        if isinstance(v, datetime.date):
            if v > datetime.date.today():
                raise ValueError("La fecha de ingreso no puede ser en el futuro")
            return v

        patron = r"^(0[1-9]|[12][0-9]|3[01])/(0[1-9]|1[012])/\d{4}$"
        if not isinstance(v, str) or not re.match(patron, v):
            raise ValueError('La fecha debe tener formato DD/MM/AAAA')

        try:
            parsed_date = datetime.datetime.strptime(v, "%d/%m/%Y").date()
            if parsed_date > datetime.date.today():
                raise ValueError("La fecha de ingreso no puede ser en el futuro")
            return parsed_date
        except ValueError as e:
            # Re-raise with our custom message or the one from strptime if it's the future date error
            if "futuro" in str(e):
                raise
            raise ValueError('Fecha inválida (ej. 31 de febrero)')

    @field_validator('estatus', mode='before')
    @classmethod
    def validar_estatus(cls, v):
        """Debe ser Inscrito, Baja o Graduado."""
        if v not in ESTATUS_VALIDOS:
            raise ValueError(f'El estatus debe ser uno de: {", ".join(ESTATUS_VALIDOS)}')
        return v


class CarreraSchema(BaseModel):
    """Regla para revisar el nombre de carrera."""

    nombre: str = Field(...)

    @field_validator('nombre', mode='before')
    @classmethod
    def limpiar_nombre(cls, v):
        """Revisa el largo del nombre de la carrera."""
        v = str(v).strip()
        if len(v) < 3:
            raise ValueError('El nombre de la carrera debe tener al menos 3 caracteres')
        if len(v) > 100:
            raise ValueError('El nombre de la carrera no debe exceder 100 caracteres')
        return v


class CalificacionSchema(BaseModel):
    """Reglas para la calificación de un alumno."""

    id_alumno: int = Field(...)
    materia: str = Field(...)
    puntaje: float = Field(...)

    @field_validator('materia', mode='before')
    @classmethod
    def validar_materia(cls, v):
        v = str(v).strip()
        if len(v) < 2:
            raise ValueError('El nombre de la materia debe tener al menos 2 caracteres.')
        if len(v) > 100:
            raise ValueError('El nombre de la materia no debe exceder 100 caracteres.')
        return v

    @field_validator('puntaje', mode='before')
    @classmethod
    def validar_puntaje(cls, v):
        try:
            val = float(str(v).replace(',', '.'))
        except ValueError:
            raise ValueError('El puntaje debe ser un número (ej. 8.5).')
        
        if not (0 <= val <= 10):
            raise ValueError('El puntaje debe estar entre 0 y 10.')
        return val


class UsuarioSchema(BaseModel):
    """Reglas para la creación de un usuario."""

    username: str = Field(...)
    password: str = Field(...)
    is_admin: bool = Field(default=False)

    @field_validator('username', mode='before')
    @classmethod
    def validar_username(cls, v):
        v = str(v).strip()
        if len(v) < 3:
            raise ValueError('El nombre de usuario debe tener al menos 3 caracteres.')
        if len(v) > 50:
            raise ValueError('El nombre de usuario no debe exceder 50 caracteres.')
        return v

    @field_validator('password', mode='before')
    @classmethod
    def validar_password(cls, v):
        if len(v) < 6:
            raise ValueError('La contraseña debe tener al menos 6 caracteres.')
        return str(v)
