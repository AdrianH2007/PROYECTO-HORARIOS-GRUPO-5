from Persistencia import GestorUsuario
from Clases import Usuario
from Clases.coordinador import CoordinadorAcademico


class Administrador(Usuario.Usuario):
    def __init__(self, usuario, contrasena):
        super().__init__(usuario, contrasena, rol="Administrador")

    def iniciarSesion(self, contrasena=None):
        if self.estado != "Activo":
            print("El usuario administrador está inactivo.")
            return False
        if contrasena is not None and contrasena != self.contrasena:
            print("Contraseña incorrecta.")
            return False
        self.sesionActiva = True
        print(f"Sesión iniciada correctamente como Administrador ({self.nombreUsuario}).")
        return True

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

        if tipo not in (1, 2, "administrador", "coordinador"):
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

        validacion, nuevo_id = GestorUsuario.verificarExistencia(nombreU, "usuario")
        if not validacion:
            print("El nombre de usuario ya existe en otra cuenta.")
            return False

        id_str = str(nuevo_id)
        if tipo in (1, "administrador"):
            clave = "administrador"
            nueva_inst = Administrador(nombreU, passwordU)
            GestorUsuario.usuario_admin[nuevo_id] = nueva_inst
        else:
            clave = "coordinador"
            nueva_inst = CoordinadorAcademico(nombreU, passwordU)
            GestorUsuario.usuario_coord[nuevo_id] = nueva_inst

        cuentas = GestorUsuario.cargarCuentasJson()
        cuentas.setdefault(clave, {})
        cuentas[clave][id_str] = {
            "usuario": nombreU,
            "contrasena": passwordU,
            "estado": "Activo",
        }
        GestorUsuario.guardarCuentasJson(cuentas)
        print(f"Cuenta '{nombreU}' ({clave}) creada correctamente.")
        return True

    def registrarCuentas(self, *args, **kwargs):
        return self.registrarCuenta(*args, **kwargs)

    def modificarCuenta(self):
        try:
            opcion = int(
                input("Ingrese 1 si quiere modificar una cuenta de Administrador o 2 si quiere modificar una de Coordinador: ").strip()
            )
        except ValueError:
            print("Opción inválida.")
            return False

        if opcion not in (1, 2):
            print("Opción inválida.")
            return False

        clave = "administrador" if opcion == 1 else "coordinador"
        dicc = GestorUsuario.usuario_admin if opcion == 1 else GestorUsuario.usuario_coord

        nombreU = input("Ingrese el nombre de usuario a modificar: ").strip()
        cuentas = GestorUsuario.cargarCuentasJson()
        id_encontrado = None
        for id_str, datos in cuentas.get(clave, {}).items():
            if datos.get("usuario") == nombreU:
                id_encontrado = int(id_str)
                break

        if id_encontrado is None:
            print(f"No se encontró la cuenta '{nombreU}' en {clave}.")
            return False

        id_str = str(id_encontrado)
        print("¿Qué desea modificar?")
        print("1. Nombre de usuario\n2. Contraseña\n3. Cambiar estado (Activo/Inactivo)")
        op = input("Opción: ").strip()

        match op:
            case "1":
                nuevo = input("Ingrese el nuevo nombre de usuario: ").strip()
                if not nuevo:
                    print("El nombre no puede estar vacío.")
                    return False
                libre, _ = GestorUsuario.verificarExistencia(nuevo, "usuario")
                if not libre:
                    print("Ese nombre de usuario ya está en uso.")
                    return False
                dicc[id_encontrado].usuario = nuevo
                cuentas[clave][id_str]["usuario"] = nuevo
                GestorUsuario.guardarCuentasJson(cuentas)
                print("Nombre de usuario actualizado correctamente.")
                return True
            case "2":
                nuevo = input("Ingrese la nueva contraseña: ").strip()
                if not nuevo:
                    print("La contraseña no puede estar vacía.")
                    return False
                dicc[id_encontrado].contrasena = nuevo
                cuentas[clave][id_str]["contrasena"] = nuevo
                GestorUsuario.guardarCuentasJson(cuentas)
                print("Contraseña actualizada correctamente.")
                return True
            case "3":
                actual = cuentas[clave][id_str].get("estado", "Activo")
                nuevo_estado = "Inactivo" if actual == "Activo" else "Activo"
                dicc[id_encontrado].estado = nuevo_estado
                cuentas[clave][id_str]["estado"] = nuevo_estado
                GestorUsuario.guardarCuentasJson(cuentas)
                print(f"Estado cambiado a {nuevo_estado}.")
                return True
            case _:
                print("Opción no válida.")
                return False

    def modificarCuentas(self):
        return self.modificarCuenta()

    def eliminarCuenta(self):
        try:
            opcion = int(
                input("Ingrese 1 si quiere eliminar una cuenta de Administrador o 2 si quiere eliminar una de Coordinador: ").strip()
            )
        except ValueError:
            print("Opción inválida.")
            return False

        if opcion not in (1, 2):
            print("Opción inválida.")
            return False

        clave = "administrador" if opcion == 1 else "coordinador"
        dicc = GestorUsuario.usuario_admin if opcion == 1 else GestorUsuario.usuario_coord

        nombreU = input("Ingrese el nombre del usuario que quiera eliminar: ").strip()
        if nombreU == self.nombreUsuario:
            print("No puede eliminar la cuenta con la que tiene sesión iniciada.")
            return False

        cuentas = GestorUsuario.cargarCuentasJson()
        id_encontrado = None
        for id_str, datos in cuentas.get(clave, {}).items():
            if datos.get("usuario") == nombreU:
                id_encontrado = id_str
                break

        if id_encontrado is None:
            print(f"La cuenta '{nombreU}' no existe en {clave}.")
            return False

        dicc.pop(int(id_encontrado), None)
        cuentas[clave].pop(id_encontrado, None)
        GestorUsuario.guardarCuentasJson(cuentas)
        print("Se ha eliminado la cuenta correctamente.")
        return True

    def eliminarCuentas(self):
        return self.eliminarCuenta()

    def listarCuentas(self):
        print("\n--- Cuentas Registradas ---")
        print("Administradores:")
        if not GestorUsuario.usuario_admin:
            print("  (Ninguno)")
        for uid, u in GestorUsuario.usuario_admin.items():
            print(f"  [{uid}] {u.nombreUsuario} | Estado: {u.estado}")

        print("Coordinadores:")
        if not GestorUsuario.usuario_coord:
            print("  (Ninguno)")
        for uid, u in GestorUsuario.usuario_coord.items():
            print(f"  [{uid}] {u.nombreUsuario} | Estado: {u.estado}")
