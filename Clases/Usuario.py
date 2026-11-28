from abc import ABC, abstractmethod


class Usuario(ABC):
    estado = "Activo"

    def __init__(self, usuario, contrasena, rol="Usuario"):
        self._nombreUsuario = usuario
        self.contrasena = contrasena
        self.rol = rol
        self.estado = "Activo"
        self.sesionActiva = False

    @property
    def nombreUsuario(self):
        return self._nombreUsuario

    @nombreUsuario.setter
    def nombreUsuario(self, valor):
        self._nombreUsuario = valor

    @property
    def usuario(self):
        return self._nombreUsuario

    @usuario.setter
    def usuario(self, valor):
        self._nombreUsuario = valor

    @abstractmethod
    def iniciarSesion(self, contrasena=None):
        pass

    @abstractmethod
    def cerrarSesion(self):
        pass
