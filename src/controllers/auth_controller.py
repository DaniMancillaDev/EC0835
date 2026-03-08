from pydantic import ValidationError
from src.controllers.base_controller import BaseController
from src.utils.validators import UsuarioSchema
from src.utils.security import hash_password

class AuthController(BaseController):
    """Controlador para administrar sesiones y registros de usuarios administradores."""
    
    def autenticar(self, username, password):
        """Valida credenciales y concede acceso."""
        return self.db.autenticar_usuario(username, password)

    def crear_usuario(self, username: str, password: str, is_admin: bool = False):
        """Crea un usuario con contraseña segura tras pasar la validación."""
        try:
            datos = UsuarioSchema(
                username=self._clean_text(username), 
                password=password,
                is_admin=is_admin
            )
            return self.db.agregar_usuario(datos.username, hash_password(datos.password), datos.is_admin)
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def obtener_usuarios(self):
        """Devuelve la lista de todos los usuarios registrados."""
        return self.db.obtener_usuarios()

    def cambiar_estado_usuario(self, usuario_id: int):
        """Activa o desactiva un usuario según su estado actual."""
        return self.db.toggle_usuario_activo(usuario_id)
