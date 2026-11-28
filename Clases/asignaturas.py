DIAS_VALIDOS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes")


def normalizar_dia(dia):
    if not dia:
        return None
    quitar = str.maketrans("áéíóúÁÉÍÓÚ", "aeiouAEIOU")
    limpio = str(dia).strip().lower().translate(quitar)
    for d in DIAS_VALIDOS:
        if d.lower().translate(quitar) == limpio:
            return d
    return None


class Asignatura:
    def __init__(self, nombre, cantidadHoras, dias=None, paralelos=None, requierePractica=False):
        self.nombre = str(nombre).strip()
        self.cantidadHoras = int(cantidadHoras)
        self.dias = [normalizar_dia(d) or str(d).strip() for d in (dias or []) if str(d).strip()]
        self.paralelos = [str(p).strip().upper() for p in (paralelos or ["A"]) if str(p).strip()]
        self.requierePractica = bool(requierePractica)

        # Relaciones del diagrama de clases
        self.docentes = []   # Lista de instancias Docente
        self.horarios = []   # Lista de instancias Horario
        self.cursos = []     # Lista de instancias Curso
        self.jornadas = []   # Lista de instancias JornadaAcademica

    # Alias de compatibilidad con atributos previos en mayúscula
    @property
    def Nombre(self):
        return self.nombre

    @Nombre.setter
    def Nombre(self, valor):
        self.nombre = str(valor).strip()

    @property
    def CantidadHoras(self):
        return self.cantidadHoras

    @property
    def Dias(self):
        return self.dias

    @property
    def Paralelos(self):
        return self.paralelos

    @property
    def Docentes(self):
        return self.docentes

    @property
    def Horarios(self):
        return self.horarios

    @property
    def Cursos(self):
        return self.cursos

    @property
    def Jornadas(self):
        return self.jornadas

    def registrarAsignatura(self):
        from Persistencia import GestorAcademico

        nombre = input("Ingrese el nombre de la asignatura a registrar: ").strip()
        if not nombre:
            print("El nombre es obligatorio.")
            return None

        if GestorAcademico.buscarAsignatura(nombre):
            print(f"La asignatura '{nombre}' ya existe en el sistema.")
            return None

        while True:
            try:
                cantidadHoras = int(input("Ingrese la cantidad de horas de la asignatura durante el periodo: ").strip())
                if cantidadHoras > 0:
                    break
                print("Debe ser mayor a cero.")
            except ValueError:
                print("Tipo de dato no válido, ingrese solo números enteros.")

        while True:
            try:
                cantidadDias = int(input("Ingrese la cantidad de días a la semana (1-5): ").strip())
                if 1 <= cantidadDias <= 5:
                    break
                print("Ingrese un valor entre 1 y 5.")
            except ValueError:
                print("Tipo de dato no válido, ingrese solo números enteros.")

        dias = []
        for i in range(cantidadDias):
            while True:
                dato = input(f"Ingrese el día {i + 1} (Lunes a Viernes): ").strip()
                norm = normalizar_dia(dato)
                if norm and norm not in dias:
                    dias.append(norm)
                    break
                print("Día inválido o repetido. Use Lunes, Martes, Miércoles, Jueves o Viernes.")

        while True:
            try:
                cantParalelos = int(input("Ingrese cuántos paralelos recibirán la asignatura: ").strip())
                if cantParalelos > 0:
                    break
                print("Debe ser mayor a cero.")
            except ValueError:
                print("Tipo de dato no válido, ingrese solo números enteros.")

        paralelos = []
        for i in range(cantParalelos):
            dato = input(f"Ingrese el paralelo {i + 1} (ej. A): ").strip().upper()
            if dato and dato not in paralelos:
                paralelos.append(dato)

        req_prac_txt = input("¿Requiere aula práctica/laboratorio? (s/n): ").strip().lower()
        req_prac = req_prac_txt == "s"

        nueva = Asignatura(nombre, cantidadHoras, dias, paralelos or ["A"], requierePractica=req_prac)
        GestorAcademico.asignaturas[nueva.nombre] = nueva
        GestorAcademico.guardarAsignaturas()
        print("Asignatura registrada correctamente.")
        return nueva

    def editarAsignatura(self, campo=None, nuevoValor=None):
        from Persistencia import GestorAcademico

        nombre_anterior = self.nombre
        if campo is None:
            print("¿Qué desea editar?")
            print("1. Nombre\n2. Cantidad de horas\n3. Días\n4. Paralelos\n5. Requiere aula práctica")
            campo = input("Opción: ").strip()

        match str(campo):
            case "1" | "nombre":
                nuevo = nuevoValor if nuevoValor is not None else input(f"Ingrese nuevo nombre para {self.nombre}: ").strip()
                if not nuevo:
                    print("El nombre no puede estar vacío.")
                    return False
                existente = GestorAcademico.buscarAsignatura(nuevo)
                if existente and existente is not self:
                    print(f"Ya existe otra asignatura llamada '{nuevo}'.")
                    return False
                if nombre_anterior in GestorAcademico.asignaturas:
                    GestorAcademico.asignaturas.pop(nombre_anterior)
                self.nombre = nuevo
                GestorAcademico.asignaturas[self.nombre] = self
            case "2" | "cantidadHoras":
                val = int(nuevoValor if nuevoValor is not None else input("Nueva cantidad de horas: ").strip())
                if val <= 0:
                    print("Debe ser mayor a cero.")
                    return False
                self.cantidadHoras = val
            case "3" | "dias":
                if isinstance(nuevoValor, list):
                    self.dias = [normalizar_dia(d) or d for d in nuevoValor]
                else:
                    cant = int(input("Cantidad de días por semana: ").strip())
                    nuevos_dias = []
                    for i in range(cant):
                        norm = normalizar_dia(input(f"Día {i + 1}: ").strip())
                        if norm and norm not in nuevos_dias:
                            nuevos_dias.append(norm)
                    self.dias = nuevos_dias
            case "4" | "paralelos":
                if isinstance(nuevoValor, list):
                    self.paralelos = [str(p).strip().upper() for p in nuevoValor if str(p).strip()]
                else:
                    cant = int(input("Cantidad de paralelos: ").strip())
                    self.paralelos = [input(f"Paralelo {i + 1}: ").strip().upper() for i in range(cant)]
            case "5" | "requierePractica":
                if nuevoValor is not None:
                    self.requierePractica = bool(nuevoValor)
                else:
                    self.requierePractica = input("¿Requiere aula práctica? (s/n): ").strip().lower() == "s"
            case _:
                print("Opción inválida.")
                return False

        GestorAcademico.guardarTodo()
        print(f"Asignatura '{self.nombre}' actualizada correctamente.")
        return True

    def actualizarAsignatura(self, **kwargs):
        from Persistencia import GestorAcademico

        nombre_anterior = self.nombre
        if "nombre" in kwargs and kwargs["nombre"]:
            nuevo = str(kwargs["nombre"]).strip()
            existente = GestorAcademico.buscarAsignatura(nuevo)
            if existente and existente is not self:
                return False
            if nombre_anterior in GestorAcademico.asignaturas:
                GestorAcademico.asignaturas.pop(nombre_anterior)
            self.nombre = nuevo
            GestorAcademico.asignaturas[self.nombre] = self
        if "cantidadHoras" in kwargs and kwargs["cantidadHoras"] is not None:
            self.cantidadHoras = int(kwargs["cantidadHoras"])
        if "dias" in kwargs and kwargs["dias"] is not None:
            self.dias = [normalizar_dia(d) or str(d).strip() for d in kwargs["dias"]]
        if "paralelos" in kwargs and kwargs["paralelos"] is not None:
            self.paralelos = [str(p).strip().upper() for p in kwargs["paralelos"]]
        if "requierePractica" in kwargs and kwargs["requierePractica"] is not None:
            self.requierePractica = bool(kwargs["requierePractica"])
        GestorAcademico.guardarTodo()
        return True

    @staticmethod
    def consultarAsignatura(nombre=None):
        from Persistencia import GestorAcademico

        if nombre is None:
            nombre = input("Ingrese el nombre de la asignatura a consultar: ").strip()
        asig = GestorAcademico.buscarAsignatura(nombre)
        if not asig:
            print("Asignatura no encontrada en el sistema.")
            return None
        print(asig)
        return asig

    @staticmethod
    def eliminarAsignatura(nombre=None):
        from Persistencia import GestorAcademico

        if nombre is None:
            nombre = input("Ingrese el nombre de la asignatura a eliminar: ").strip()
        return GestorAcademico.eliminarAsignatura(nombre)

    def asignarDocentes(self, docente):
        nombre_doc = docente.nombre if hasattr(docente, "nombre") else str(docente).strip()
        ya_esta = any(
            (d.nombre if hasattr(d, "nombre") else str(d)).lower() == nombre_doc.lower()
            for d in self.docentes
        )
        if not ya_esta:
            self.docentes.append(docente)
        if hasattr(docente, "asignaturas"):
            ya_en_doc = any(
                (a.nombre if hasattr(a, "nombre") else str(a)).lower() == self.nombre.lower()
                for a in docente.asignaturas
            )
            if not ya_en_doc:
                docente.asignaturas.append(self)
        return True

    def asignarHorarios(self, horario):
        if horario not in self.horarios:
            self.horarios.append(horario)
        return True

    def agruparJornada(self, jornada):
        hora = jornada.horaClase if hasattr(jornada, "horaClase") else str(jornada).strip()
        ya_esta = any(
            (j.horaClase if hasattr(j, "horaClase") else str(j)) == hora
            for j in self.jornadas
        )
        if not ya_esta:
            self.jornadas.append(jornada)
        return True

    def asignarCurso(self, curso):
        nombre_c = curso.nombre if hasattr(curso, "nombre") else str(curso).strip()
        ya_esta = any(
            (c.nombre if hasattr(c, "nombre") else str(c)).lower() == nombre_c.lower()
            for c in self.cursos
        )
        if not ya_esta:
            self.cursos.append(curso)
        if hasattr(curso, "asignaturas"):
            ya_en_curso = any(
                (a.nombre if hasattr(a, "nombre") else str(a)).lower() == self.nombre.lower()
                for a in curso.asignaturas
            )
            if not ya_en_curso:
                curso.asignaturas.append(self)
        return True

    def aDiccionario(self):
        return {
            "Nombre": self.nombre,
            "Cantidad de Horas": self.cantidadHoras,
            "Cantidad de dias": len(self.dias),
            "Dias que se imparte": list(self.dias),
            "Cantidad de paralelos": len(self.paralelos),
            "Paralelos": list(self.paralelos),
            "requierePractica": self.requierePractica,
            "Jornadas": [j.horaClase if hasattr(j, "horaClase") else str(j) for j in self.jornadas],
        }

    @staticmethod
    def desdeDiccionario(d):
        dias = d.get("Dias que se imparte", [])
        paralelos = d.get("Paralelos", ["A"])
        asig = Asignatura(
            d.get("Nombre", ""),
            d.get("Cantidad de Horas", 40),
            dias=dias,
            paralelos=paralelos,
            requierePractica=d.get("requierePractica", False),
        )
        return asig

    def __str__(self):
        docs = ", ".join(d.nombre if hasattr(d, "nombre") else str(d) for d in self.docentes) or "Sin asignar"
        cursos = ", ".join(c.nombre if hasattr(c, "nombre") else str(c) for c in self.cursos) or "Sin asignar"
        jornadas = ", ".join(j.horaClase if hasattr(j, "horaClase") else str(j) for j in self.jornadas) or "Todas"
        tipo = "Práctica" if self.requierePractica else "Teórica"
        return (
            f"Asignatura '{self.nombre}' | Horas: {self.cantidadHoras} | "
            f"Días: {', '.join(self.dias) or 'Libres'} | Paralelos: {', '.join(self.paralelos)} | "
            f"Tipo aula: {tipo} | Docentes: {docs} | Cursos: {cursos} | Jornadas: {jornadas}"
        )
