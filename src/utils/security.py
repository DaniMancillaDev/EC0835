"""Herramientas para proteger contraseñas."""
import bcrypt


def hash_password(password: str) -> str:
    """Convierte la contraseña usando bcrypt, que incluye automáticamente un salt robusto."""
    salt = bcrypt.gensalt(rounds=12) # Factor de costo (lento para evitar fuerza bruta)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password_plain: str, stored: str) -> bool:
    """Comprueba si la contraseña escrita es la correcta."""
    try:
        return bcrypt.checkpw(password_plain.encode('utf-8'), stored.encode('utf-8'))
    except Exception:
        return False
