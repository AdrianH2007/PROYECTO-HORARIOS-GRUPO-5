import tkinter as tk
from Interfaces.InterfazCoordinador import InterfazCoordinador


if __name__ == "__main__":
    ventana = tk.Tk()
    interfaz = InterfazCoordinador(ventana)
    ventana.mainloop()