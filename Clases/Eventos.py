from abc import ABC, abstractmethod
from datetime import datetime


class Evento:
    def __init__(self, accion, detalle, usuario, rol):
        self.fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.accion = accion
        self.detalle = detalle
        self.usuario = usuario
        self.rol = rol


class Observador(ABC):
    @abstractmethod
    def actualizar(self, evento): ...


class Eventos:
    """Sujeto: mantiene los observadores y la sesión actual."""
    _observadores = []
    _usuario = "Sistema"
    _rol = ""

    @staticmethod
    def suscribir(observador):
        if observador not in Eventos._observadores:
            Eventos._observadores.append(observador)

    @staticmethod
    def desuscribir(observador):
        if observador in Eventos._observadores:
            Eventos._observadores.remove(observador)

    @staticmethod
    def establecerSesion(usuario, rol):
        Eventos._usuario = usuario
        Eventos._rol = rol

    @staticmethod
    def limpiarSesion():
        Eventos._usuario = "Sistema"
        Eventos._rol = ""

    @staticmethod
    def notificar(accion, detalle=""):
        evento = Evento(accion, detalle, Eventos._usuario, Eventos._rol)
        for obs in list(Eventos._observadores):
            try:
                obs.actualizar(evento)
            except Exception as error:
                # un observador que falla no debe romper la acción principal
                print(f"Error en observador {type(obs).__name__}: {error}")


class ObservadorLog(Observador):
    def actualizar(self, evento):
        from Persistencia import GestorLog  # import dentro: evita el ciclo
        GestorLog.registrar(evento.usuario, evento.rol, evento.accion, evento.detalle)