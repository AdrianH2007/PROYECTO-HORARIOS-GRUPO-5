from abc import ABC, abstractmethod
from typing import Protocol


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

    def iniciarSesion(self, contrasena):
        if self.estado != "Activo":
            print(f"El usuario {self.rol.lower()} está inactivo.")
            return False
        if contrasena != self.contrasena:
            print("Contraseña incorrecta.")
            return False
        self.sesionActiva = True
        self._alIniciarSesion()
        print(f"Sesión iniciada correctamente como {self.rol} ({self.nombreUsuario}).")
        return True

    def _alIniciarSesion(self):
        """Gancho opcional: lo propio de cada rol al iniciar sesión."""
        pass

    @abstractmethod
    def cerrarSesion(self):
        pass

class RepositorioCuentas(Protocol):
    usuario_admin: dict
    usuario_coord: dict

    def verificarExistencia(self, dato, comparador, opcionEliminar=0): ...

    def cargarCuentasJson(self): ...

    def guardarCuentasJson(self, cuentas): ...

class FabricaCuentas:
    _roles = {}  
    _atajos = {}  

    @classmethod
    def registrar(cls, clave, clase, atributoRepositorio, atajo=None):
        clave = str(clave).strip().lower()
        cls._roles[clave] = {
            "clase": clase,
            "repositorio": atributoRepositorio,
            "atajo": atajo,
        }
        if atajo is not None:
            cls._atajos[atajo] = clave

    @classmethod
    def resolver(cls, tipo):
        if tipo in cls._atajos:
            return cls._atajos[tipo]
        clave = str(tipo).strip().lower()
        return clave if clave in cls._roles else None

    @classmethod
    def crear(cls, clave, usuario, contrasena):
        return cls._roles[clave]["clase"](usuario, contrasena)

    @classmethod
    def atributoRepositorio(cls, clave):
        return cls._roles[clave]["repositorio"]

    @classmethod
    def claves(cls):
        return list(cls._roles.keys())