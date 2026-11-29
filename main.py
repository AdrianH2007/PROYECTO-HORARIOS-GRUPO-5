import tkinter as tk
from Interfaces.InterfazLogin import InterfazLogin
from Interfaces.InterfazCoordinador import InterfazCoordinador
from Interfaces.InterfazAdministrador import InterfazAdmin
from Clases.Usuario import FabricaCuentas
from Clases.Administrador import Administrador
from Clases.coordinador import CoordinadorAcademico
from Clases.Eventos import Eventos, ObservadorLog

Eventos.suscribir(ObservadorLog())
FabricaCuentas.registrar("administrador", Administrador, "usuario_admin", atajo=1)
FabricaCuentas.registrar("coordinador", CoordinadorAcademico, "usuario_coord", atajo=2)


def iniciar_aplicacion():
    ventana = tk.Tk()

    def al_autenticar(usuario_obj):
        for widget in ventana.winfo_children():
            widget.destroy()

        Eventos.establecerSesion(usuario_obj.nombreUsuario, usuario_obj.rol)
        Eventos.notificar("Inicio de sesión")
        
        if usuario_obj.rol == "Coordinador":
            InterfazCoordinador(ventana, coordinador=usuario_obj)
        elif usuario_obj.rol == "Administrador":
            InterfazAdmin(ventana, administrador=usuario_obj)

    InterfazLogin(ventana, al_iniciar_sesion=al_autenticar)
    ventana.mainloop()


if __name__ == "__main__":
    iniciar_aplicacion()