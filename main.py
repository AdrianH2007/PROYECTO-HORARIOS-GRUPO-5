import tkinter as tk
from Interfaces.InterfazLogin import InterfazLogin
from Interfaces.InterfazCoordinador import InterfazCoordinador
from Clases.Usuario import FabricaCuentas
from Clases.Administrador import Administrador
from Clases.coordinador import CoordinadorAcademico

FabricaCuentas.registrar("administrador", Administrador, "usuario_admin", atajo=1)
FabricaCuentas.registrar("coordinador", CoordinadorAcademico, "usuario_coord", atajo=2)


def iniciar_aplicacion():
    ventana = tk.Tk()

    def al_autenticar(usuario_obj):
        for widget in ventana.winfo_children():
            widget.destroy()

        if usuario_obj.rol == "Coordinador":
            InterfazCoordinador(ventana, coordinador=usuario_obj)
        elif usuario_obj.rol == "Administrador":
            from tkinter import messagebox
            messagebox.showinfo(
                "Administrador",
                f"Bienvenido, {usuario_obj.nombreUsuario}.\n"
                "Cuando la interfaz de Administrador esté lista, se abrirá aquí.",
            )
            InterfazLogin(ventana, al_iniciar_sesion=al_autenticar)

    InterfazLogin(ventana, al_iniciar_sesion=al_autenticar)
    ventana.mainloop()


if __name__ == "__main__":
    iniciar_aplicacion()