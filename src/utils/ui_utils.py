"""Herramientas de interfaz gráfica para no repetir código."""


def centrar_ventana(ventana, ancho: int, alto: int):
    """Pone la ventana en el centro de la pantalla."""
    ventana.update_idletasks()   # Asegura que winfo_screenwidth sea preciso
    x = (ventana.winfo_screenwidth()  - ancho) // 2
    y = (ventana.winfo_screenheight() - alto)  // 2
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
