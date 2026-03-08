class BaseController:
    """Clase base de controladores para utilidades comunes y conexión a BD."""
    def __init__(self, db_manager):
        self.db = db_manager

    def _clean_text(self, value):
        """Limpia un texto: quita espacios al inicio/final y comillas accidentales."""
        if value is None:
            return ""
        s = str(value).strip()
        # Quitar comillas si el usuario las escribió sin querer
        if len(s) >= 2 and ((s[0] == "'" and s[-1] == "'") or (s[0] == '"' and s[-1] == '"')):
            s = s[1:-1].strip()
        return s

    def _clean_pydantic_msg(self, msg):
        """Limpia el mensaje de error de validación para mostrarlo al usuario."""
        s = str(msg).strip()
        lower = s.lower()
        if lower.startswith('value error,'):
            return s[len('value error,'):].strip()
        if lower.startswith('value error:'):
            return s[len('value error:'):].strip()
        return s
