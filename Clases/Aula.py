class Aula:
    def __init__(self, nombre, cantidadMesas, cantidadSillas, estado="Valida", id_aula=None):
        self.id = id_aula
        self.nombre = str(nombre).strip()
        self.cantidadMesas = int(cantidadMesas)
        self.cantidadSillas = int(cantidadSillas)
        self.estado = estado
        self.tipo = "teorica"

    def verificarCapacidad(self, cantidadEstudiantes):
        if self.estado == "Inactivo":
            return False
        return self.cantidadSillas >= int(cantidadEstudiantes)

    @staticmethod
    def ingresarCapacidad():
        while True:
            try:
                mesas = int(input("Ingrese la cantidad de mesas: ").strip())
                sillas = int(input("Ingrese la cantidad de sillas: ").strip())
                if mesas > 0 and sillas > 0:
                    return mesas, sillas
                print("Mesas y sillas deben ser mayores a cero.")
            except ValueError:
                print("Ingrese solo números enteros válidos.")

    @staticmethod
    def registrarAula(tipo=None, nombre=None, mesas=None, sillas=None, equipos=None):
        from Persistencia import GestorAula

        if tipo is None:
            op = input("Tipo de aula (1. Teórica, 2. Práctica): ").strip()
            tipo = "teorica" if op == "1" else "practica" if op == "2" else op
        if nombre is None:
            nombre = input("Ingrese el nombre del aula: ").strip()
        if mesas is None or sillas is None:
            mesas, sillas = Aula.ingresarCapacidad()
        if tipo.strip().lower() == "practica" and equipos is None:
            while True:
                try:
                    equipos = int(input("Ingrese la cantidad de equipos: ").strip())
                    if equipos > 0:
                        break
                    print("La cantidad de equipos debe ser mayor a cero.")
                except ValueError:
                    print("Ingrese un número entero válido.")

        return GestorAula.registrarAula(tipo, nombre, mesas, sillas, equipos)

    @staticmethod
    def consultarAula(nombre=None):
        from Persistencia import GestorAula

        if nombre is None:
            nombre = input("Ingrese el nombre del aula: ").strip()
        aula = GestorAula.buscarPorNombre(nombre)
        if not aula:
            print("El aula que busca no existe.")
            return None
        print(aula.descripcion())
        return aula

    @staticmethod
    def asignarAula(gestorHorario, idHorario, nombreAula=None):
        from Persistencia import GestorAula

        if nombreAula is None:
            nombreAula = input("Ingrese el nombre del aula: ").strip()
        aula = GestorAula.buscarPorNombre(nombreAula)
        if not aula:
            print("El aula que busca no existe.")
            return False

        for dia, lista in gestorHorario.horarios.items():
            for h in lista:
                if str(h["id"]) == str(idHorario):
                    aulaAnterior = h.get("aula", "")
                    h["aula"] = aula.nombre
                    h["tipoAula"] = aula.tipo
                    if gestorHorario._verificarCruce(h, dia, idExcluir=idHorario):
                        h["aula"] = aulaAnterior
                        return False
                    gestorHorario.guardarHorarios()
                    print(f"Se asignó el aula '{aula.nombre}' al horario [{idHorario}].")
                    return True

        print("No se encontró el horario indicado.")
        return False

    @staticmethod
    def editarAula(nombre=None, campo=None, nuevoValor=None):
        from Persistencia import GestorAula

        if nombre is None:
            nombre = input("Ingrese el nombre del aula que desea editar: ").strip()
        aula = GestorAula.buscarPorNombre(nombre)
        if not aula:
            print("El aula que busca no existe.")
            return False

        if campo is None:
            print("¿Qué desea editar?")
            print("1. Nombre\n2. Mesas\n3. Sillas")
            if aula.tipo == "practica":
                print("4. Equipos")
            campo = input("Opción: ").strip()

        if campo in ("1", "nombre"):
            val = nuevoValor if nuevoValor is not None else input("Nuevo nombre: ").strip()
            return GestorAula.editarAula(nombre, nombre_nuevo=val)
        elif campo in ("2", "mesas"):
            val = int(nuevoValor if nuevoValor is not None else input("Nueva cantidad de mesas: ").strip())
            return GestorAula.editarAula(nombre, mesas=val)
        elif campo in ("3", "sillas"):
            val = int(nuevoValor if nuevoValor is not None else input("Nueva cantidad de sillas: ").strip())
            return GestorAula.editarAula(nombre, sillas=val)
        elif campo in ("4", "equipos"):
            if aula.tipo != "practica":
                print("Esta aula no es un aula práctica.")
                return False
            val = int(nuevoValor if nuevoValor is not None else input("Nueva cantidad de equipos: ").strip())
            return GestorAula.editarAula(nombre, equipos=val)
        else:
            print("Opción inválida.")
            return False

    @staticmethod
    def eliminarAula(nombre=None):
        from Persistencia import GestorAula

        if nombre is None:
            nombre = input("Ingrese el nombre del aula que quiera eliminar: ").strip()
        return GestorAula.eliminarAula(nombre)

    def aDiccionario(self):
        return {
            "nombre": self.nombre,
            "mesas": self.cantidadMesas,
            "sillas": self.cantidadSillas,
            "estado": self.estado,
        }

    def descripcion(self):
        return (
            f"Aula Teórica '{self.nombre}' | Mesas: {self.cantidadMesas} | "
            f"Sillas: {self.cantidadSillas} | Estado: {self.estado}"
        )

    def __str__(self):
        return self.descripcion()
