class Docente:
    def __init__(self, nombre, asignaturas=None):
        self.nombre = str(nombre).strip()
        self.asignaturas = list(asignaturas) if asignaturas else []

    def impartirAsignatura(self, asignatura):
        nombre_asig = asignatura.nombre if hasattr(asignatura, "nombre") else str(asignatura).strip()
        ya_existe = any(
            (a.nombre if hasattr(a, "nombre") else str(a)).lower() == nombre_asig.lower()
            for a in self.asignaturas
        )
        if not ya_existe:
            self.asignaturas.append(asignatura)

        if hasattr(asignatura, "asignarDocentes"):
            asignatura.asignarDocentes(self)
        return True

    def quitarAsignatura(self, nombre_asignatura):
        objetivo = str(nombre_asignatura).strip().lower()
        self.asignaturas = [
            a for a in self.asignaturas
            if (a.nombre if hasattr(a, "nombre") else str(a)).lower() != objetivo
        ]

    def aDiccionario(self):
        return {
            "nombre": self.nombre,
            "asignaturas": [
                a.nombre if hasattr(a, "nombre") else str(a)
                for a in self.asignaturas
            ],
        }

    @staticmethod
    def desdeDiccionario(d):
        return Docente(d.get("nombre", ""), d.get("asignaturas", []))

    def __str__(self):
        nombres = [a.nombre if hasattr(a, "nombre") else str(a) for a in self.asignaturas]
        asig_txt = ", ".join(nombres) if nombres else "Sin asignaturas"
        return f"Docente: {self.nombre} | Asignaturas: {asig_txt}"
