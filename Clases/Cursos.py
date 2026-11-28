class Curso:
    def __init__(self, nombre, cantidadEstudiantes, nivel, paralelo="A", carrera="Software", asignaturas=None):
        self.nombre = str(nombre).strip()
        self.cantidadEstudiantes = int(cantidadEstudiantes)
        self.nivel = str(nivel).strip()
        self.paralelo = str(paralelo).strip().upper()
        self.carrera = str(carrera).strip()
        self.asignaturas = list(asignaturas) if asignaturas else []

    def ingresarCapacidad(self, capacidad=None):
        if capacidad is None:
            while True:
                try:
                    capacidad = int(input("Ingrese la cantidad de estudiantes del curso: ").strip())
                    if capacidad > 0:
                        break
                    print("La cantidad debe ser mayor a cero.")
                except ValueError:
                    print("Ingrese un número entero válido.")
        self.cantidadEstudiantes = int(capacidad)
        print("Capacidad del curso registrada correctamente.")
        return True

    def asignarCurso(self, asignatura=None, silencioso=False):
        if asignatura is not None:
            nombre_asig = asignatura.nombre if hasattr(asignatura, "nombre") else str(asignatura).strip()
            ya_existe = any(
                (a.nombre if hasattr(a, "nombre") else str(a)).lower() == nombre_asig.lower()
                for a in self.asignaturas
            )
            if not ya_existe:
                self.asignaturas.append(asignatura)
            if hasattr(asignatura, "asignarCurso"):
                asignatura.asignarCurso(self)
        if not silencioso:
            print(f"Curso '{self.nombre}' asignado correctamente.")
        return True

    def quitarAsignatura(self, nombre_asignatura):
        objetivo = str(nombre_asignatura).strip().lower()
        self.asignaturas = [
            a for a in self.asignaturas
            if (a.nombre if hasattr(a, "nombre") else str(a)).lower() != objetivo
        ]

    def eliminarCurso(self):
        from Persistencia import GestorAcademico
        return GestorAcademico.eliminarCurso(self.nombre)

    def editarCurso(self, campo=None, nuevoValor=None):
        if campo is None:
            print("¿Qué desea editar?")
            print("1. Nombre")
            print("2. Cantidad de estudiantes")
            print("3. Nivel")
            print("4. Paralelo")
            print("5. Carrera")
            campo = input("Ingrese una opción: ").strip()

        match str(campo):
            case "1" | "nombre":
                val = nuevoValor if nuevoValor is not None else input("Ingrese el nuevo nombre del curso: ").strip()
                if not val:
                    print("El nombre no puede estar vacío.")
                    return False
                self.nombre = val
            case "2" | "cantidadEstudiantes":
                val = int(nuevoValor if nuevoValor is not None else input("Ingrese la nueva cantidad de estudiantes: ").strip())
                if val <= 0:
                    print("La cantidad debe ser mayor a cero.")
                    return False
                self.cantidadEstudiantes = val
            case "3" | "nivel":
                self.nivel = str(nuevoValor if nuevoValor is not None else input("Ingrese el nuevo nivel del curso: ").strip())
            case "4" | "paralelo":
                self.paralelo = str(nuevoValor if nuevoValor is not None else input("Ingrese el nuevo paralelo: ").strip()).upper()
            case "5" | "carrera":
                self.carrera = str(nuevoValor if nuevoValor is not None else input("Ingrese la nueva carrera: ").strip())
            case _:
                print("Opción no válida.")
                return False

        print("Curso modificado correctamente.")
        return True

    def aDiccionario(self):
        return {
            "nombre": self.nombre,
            "cantidadEstudiantes": self.cantidadEstudiantes,
            "nivel": self.nivel,
            "paralelo": self.paralelo,
            "carrera": self.carrera,
            "asignaturas": [
                a.nombre if hasattr(a, "nombre") else str(a)
                for a in self.asignaturas
            ],
        }

    @staticmethod
    def desdeDiccionario(d):
        return Curso(
            d.get("nombre", ""),
            d.get("cantidadEstudiantes", 0),
            d.get("nivel", ""),
            d.get("paralelo", "A"),
            d.get("carrera", "Software"),
            d.get("asignaturas", []),
        )

    def __str__(self):
        asigs = [a.nombre if hasattr(a, "nombre") else str(a) for a in self.asignaturas]
        return (
            f"Curso '{self.nombre}' | Carrera: {self.carrera} | Nivel: {self.nivel} | "
            f"Paralelo: {self.paralelo} | Estudiantes: {self.cantidadEstudiantes} | "
            f"Asignaturas: {', '.join(asigs) if asigs else 'Ninguna'}"
        )
