from src.controllers.base_controller import BaseController

class SystemController(BaseController):
    """Controlador para utilidades generales de sistema como respaldos."""
    
    def respaldar_base_de_datos(self, destino_archivo):
        """Guarda una copia de la base de datos en la ruta elegida."""
        return self.db.respaldar_base_de_datos(destino_archivo)
