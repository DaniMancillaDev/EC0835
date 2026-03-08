from sqlalchemy import Column, Integer, String, Boolean
from .base import Base


class Usuario(Base):
    """Tabla de usuarios que pueden iniciar sesión."""

    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)  # Nombre de usuario, no puede repetirse
    password = Column(String(100), nullable=False)              # Contraseña hasheada (SHA-256)
    is_admin = Column(Boolean, default=False)                   # Solo admin puede gestionar usuarios
    activo = Column(Boolean, default=True)                      # False = cuenta desactivada, no puede entrar

