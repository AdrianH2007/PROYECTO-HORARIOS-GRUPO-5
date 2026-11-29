from Persistencia import GestorUsuario
from Clases import Usuario
from Clases.Usuario import FabricaCuentas, RepositorioCuentas


class Administrador(Usuario.Usuario):
    def __init__(self, usuario, contrasena, gestorCuentas: RepositorioCuentas = None):
        super().__init__(usuario, contrasena, rol="Administrador")
        self._cuentas = gestorCuentas or GestorUsuario

    def cerrarSesion(self):
        self.sesionActiva = False
        print("Sesión cerrada correctamente.")
        return True

    def registrarCuenta(self, tipo=None, nombreU=None, passwordU=None):
        if tipo is None:
            try:
                tipo = int(
                    input("Ingrese 1 si quiere crear una cuenta de Administrador o 2 si quiere crear una de Coordinador: ").strip()
                )
            except ValueError:
                print("Opción inválida.")
                return False

        clave = FabricaCuentas.resolver(tipo)
        if clave is None:
            print("Tipo de cuenta no válido. Use 1 (Administrador) o 2 (Coordinador).")
            return False

        if nombreU is None:
            nombreU = input("Ingrese el nombre de usuario nuevo: ").strip()
        if not nombreU:
            print("El nombre de usuario es obligatorio.")
            return False

        if passwordU is None:
            passwordU = input("Ingrese la contraseña para el usuario nuevo: ").strip()
        if not passwordU:
            print("La contraseña no puede estar vacía.")
            return False

        validacion, nuevo_id = self._cuentas.verificarExistencia(nombreU, "usuario")
        if not validacion:
            print("El nombre de usuario ya existe en otra cuenta.")
            return False

        id_str = str(nuevo_id)
        nueva_inst = FabricaCuentas.crear(clave, nombreU, passwordU)
        getattr(self._cuentas, FabricaCuentas.atributoRepositorio(clave))[nuevo_id] = nueva_inst

        cuentas = self._cuentas.cargarCuentasJson()
        cuentas.setdefault(clave, {})
        cuentas[clave][id_str] = {
            "usuario": nombreU,
            "contrasena": passwordU,
            "estado": "Activo",
        }
        self._cuentas.guardarCuentasJson(cuentas)
        print(f"Cuenta '{nombreU}' ({clave}) creada correctamente.")
        return True

    def registrarCuentas(self, *args, **kwargs):
        return self.registrarCuenta(*args, **kwargs)

    def modificarCuenta(self, rol, usuario, nuevaContrasena = None, nuevoEstado = None):

        clave = FabricaCuentas.resolver(rol)
        if clave is None:
            return False, "Rol invalido"

        dicc = getattr(self._cuentas, FabricaCuentas.atributoRepositorio(clave))
        cuentas = self._cuentas.cargarCuentasJson()

        id_str = None
        for k, datos in cuentas.get(clave, {}).items():
            if datos.get("usuario") == usuario:
                id_str = k
                break

        if id_str is None or int(id_str) not in dicc:
            return False, f"No se encontró la cuenta '{usuario}'."

        cuenta = dicc[int(id_str)]
        cambios = False

        nuevaContrasena = (nuevaContrasena or "").strip()
        if nuevaContrasena:
            cuenta.contrasena = nuevaContrasena
            cuentas[clave][id_str]["contrasena"] = nuevaContrasena
            cambios = True

        if nuevoEstado is not None and nuevoEstado != cuenta.estado:
            if nuevoEstado not in ("Activo", "Inactivo"):
                return False, "Estado inválido."
            cuenta.estado = nuevoEstado
            cuentas[clave][id_str]["estado"] = nuevoEstado
            cambios = True

        if not cambios:
            return False, "No hay cambios que guardar."

        self._cuentas.guardarCuentasJson(cuentas)
        return True, "Cuenta actualizada correctamente."

    def modificarCuentas(self):
        return self.modificarCuenta()

    def eliminarCuenta(self, rol, usuario):

        clave = FabricaCuentas.resolver(rol)
        if clave is None:
            return False, "Rol invalido"

        if usuario == self.nombreUsuario:
            return False, "No puede eliminar la cuenta con la que tiene sesión iniciada."
        
        dicc = getattr(self._cuentas, FabricaCuentas.atributoRepositorio(clave))
        cuentas = self._cuentas.cargarCuentasJson()

        id_str = None
        for k, datos in cuentas.get(clave, {}).items():
            if datos.get("usuario") == usuario:
                id_str = k
                break

        if id_str is None or int(id_str) not in dicc:
            return False, f"No se encontró la cuenta '{usuario}'."

        dicc.pop(int(id_str), None)
        cuentas[clave].pop(id_str, None)
        self._cuentas.guardarCuentasJson(cuentas)
        return True, "Cuenta eliminada correctamente."

    def eliminarCuentas(self):
        return self.eliminarCuenta()

    def listarCuentas(self):
        cuentas = []
        for uid, u in self._cuentas.usuario_admin.items():
            cuentas.append((uid, u.nombreUsuario, "Administrador", u.estado))
        for uid, u in self._cuentas.usuario_coord.items():
            cuentas.append((uid, u.nombreUsuario, "Coordinador", u.estado))
        return cuentas