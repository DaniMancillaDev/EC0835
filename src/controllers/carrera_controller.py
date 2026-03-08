from pydantic import ValidationError
from src.controllers.base_controller import BaseController
from src.utils.validators import CarreraSchema

class CarreraController(BaseController):
    """Controlador que se encarga del manejo de carreras académicas."""
    
    def obtener_carreras(self):
        """Trae todas las carreras para mostrarlas en el menú desplegable."""
        return self.db.obtener_carreras()

    def crear_carrera(self, nombre):
        """Valida y guarda una nueva carrera en la BD."""
        try:
            nombre_limpio = self._clean_text(nombre)
            datos = CarreraSchema(nombre=nombre_limpio)
            return self.db.agregar_carrera(datos.nombre)
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def actualizar_carrera(self, carrera_id, nombre):
        """Valida y actualiza el nombre de una carrera."""
        try:
            nombre_limpio = self._clean_text(nombre)
            # Validar con Pydantic
            CarreraSchema(nombre=nombre_limpio)
            return self.db.actualizar_carrera(carrera_id, nombre_limpio)
        except ValidationError as e:
            msg = self._clean_pydantic_msg(e.errors()[0]['msg'])
            return False, f"AVISO:{msg}"
        except Exception as e:
            return False, str(e)

    def eliminar_carrera(self, carrera_id):
        """Solicita la eliminación de una carrera."""
        return self.db.eliminar_carrera(carrera_id)
