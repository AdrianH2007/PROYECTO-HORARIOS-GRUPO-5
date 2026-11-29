from datetime import datetime

from Clases import Eventos


class Periodo:
    def __init__(self, nombre, tiempoInicio, tiempoFin, parciales, asignaturas=None, gestor=None):
        self.nombre = str(nombre).strip() if nombre is not None else ""
        self.tiempoInicio = tiempoInicio
        self.tiempoFin = tiempoFin
        self.parciales = int(parciales) if parciales is not None else 1
        self.asignaturas = list(asignaturas) if asignaturas else []
        self._gestor = gestor

    @property
    def TiempoInicio(self):
        return self.tiempoInicio

    @TiempoInicio.setter
    def TiempoInicio(self, valor):
        self.tiempoInicio = valor

    @property
    def TiempoFin(self):
        return self.tiempoFin

    @TiempoFin.setter
    def TiempoFin(self, valor):
        self.tiempoFin = valor

    @property
    def Parciales(self):
        return self.parciales

    @Parciales.setter
    def Parciales(self, valor):
        self.parciales = int(valor)

    @property
    def Asignaturas(self):
        return self.asignaturas

    @Asignaturas.setter
    def Asignaturas(self, valor):
        self.asignaturas = list(valor)

    def agregarAsignatura(self, asignatura):
        nombre_asig = asignatura.nombre if hasattr(asignatura, "nombre") else str(asignatura).strip()
        ya_existe = any(
            (a.nombre if hasattr(a, "nombre") else str(a)).lower() == nombre_asig.lower()
            for a in self.asignaturas
        )
        if not ya_existe:
            self.asignaturas.append(asignatura)
            return True
        return False

    def quitarAsignatura(self, nombre_asignatura):
        objetivo = str(nombre_asignatura).strip().lower()
        antes = len(self.asignaturas)
        self.asignaturas = [
            a for a in self.asignaturas
            if (a.nombre if hasattr(a, "nombre") else str(a)).lower() != objetivo
        ]
        return len(self.asignaturas) < antes

    @staticmethod
    def ConvertirFecha(fecha):
        return datetime.strptime(fecha, "%d/%m/%Y")

    # Delegados de compatibilidad: la consola y el guardado los hace GestionPeriodo
    def asignarPeriodo(self, *args, **kwargs):
        return GestionPeriodo(self._gestor).AsignarPeriodo(*args, **kwargs)

    def editarPeriodo(self, *args, **kwargs):
        return GestionPeriodo(self._gestor).EditarPeriodo(*args, **kwargs)

    def eliminarPeriodo(self, *args, **kwargs):
        return GestionPeriodo(self._gestor).EliminarPeriodo(*args, **kwargs)

    def aDiccionario(self):
        return {
            "Nombre": self.nombre,
            "Tiempo de inicio": self.tiempoInicio,
            "Tiempo de fin": self.tiempoFin,
            "Parciales": self.parciales,
            "Asignaturas": [
                a.aDiccionario() if hasattr(a, "aDiccionario") else {"Nombre": str(a)}
                for a in self.asignaturas
            ],
        }

    def __str__(self):
        asigs = ", ".join(a.nombre if hasattr(a, "nombre") else str(a) for a in self.asignaturas) or "Ninguna"
        return (
            f"Periodo '{self.nombre}' ({self.tiempoInicio} - {self.tiempoFin}) | "
            f"Parciales: {self.parciales} | Asignaturas: {asigs}"
        )


class GestionPeriodo:
    def __init__(self, gestor=None):
        self._gestor = gestor

    @property
    def gestor(self):
        if self._gestor is None:
            from Persistencia import GestorAcademico
            self._gestor = GestorAcademico
        return self._gestor

    @staticmethod
    def PedirFecha(mensaje):
        while True:
            fecha = input(mensaje).strip()
            try:
                datetime.strptime(fecha, "%d/%m/%Y")
                return fecha
            except ValueError:
                print("Fecha no válida, use el formato dd/mm/aaaa")

    def SeleccionarAsignaturas(self):
        GestorAcademico = self.gestor

        disponibles = list(GestorAcademico.asignaturas.values())
        if not disponibles:
            print("No hay asignaturas registradas en el sistema; el periodo quedará sin asignaturas.")
            return []

        print("\nAsignaturas disponibles:")
        for idx, a in enumerate(disponibles, 1):
            print(f"  {idx}. {a.nombre}")

        while True:
            try:
                maximo = int(input("Ingrese el máximo de asignaturas que tendrá el periodo: ").strip())
                if maximo > 0:
                    break
                print("Debe ser mayor a 0.")
            except ValueError:
                print("Tipo de dato no válido, ingrese solo números enteros mayores a 0.")

        seleccionadas = []
        while len(seleccionadas) < maximo:
            entrada = input(
                f"Ingrese nombre o número de la asignatura {len(seleccionadas) + 1} de {maximo} (Enter para terminar): "
            ).strip()
            if entrada == "":
                break

            elegida = None
            if entrada.isdigit():
                pos = int(entrada) - 1
                if 0 <= pos < len(disponibles):
                    elegida = disponibles[pos]
            else:
                elegida = GestorAcademico.buscarAsignatura(entrada)

            if not elegida:
                print(f"La asignatura '{entrada}' no existe en el sistema.")
                continue

            if any(s.nombre.lower() == elegida.nombre.lower() for s in seleccionadas):
                print(f"La asignatura '{elegida.nombre}' ya fue agregada a este periodo.")
                continue

            seleccionadas.append(elegida)
            print(f"Asignatura '{elegida.nombre}' agregada al periodo.")

        return seleccionadas

    def AsignarPeriodo(self, nombre=None, tiempoInicio=None, tiempoFin=None, parciales=None, asignaturas=None):
        GestorAcademico = self.gestor

        if nombre is None:
            nombre = input("Ingrese el nombre del periodo a registrar: ").strip()
        if not nombre:
            print("El nombre del periodo es obligatorio.")
            return None

        if GestorAcademico.buscarPeriodo(nombre):
            print(f"El periodo '{nombre}' ya existe en el sistema.")
            return None

        if tiempoInicio is None:
            tiempoInicio = self.PedirFecha("Ingrese la fecha de inicio del periodo (dd/mm/aaaa): ")
        if tiempoFin is None:
            tiempoFin = self.PedirFecha("Ingrese la fecha de fin del periodo (dd/mm/aaaa): ")

        while Periodo.ConvertirFecha(tiempoFin) <= Periodo.ConvertirFecha(tiempoInicio):
            print("La fecha de fin debe ser posterior a la fecha de inicio.")
            tiempoFin = self.PedirFecha("Ingrese la fecha de fin del periodo (dd/mm/aaaa): ")

        if parciales is None:
            while True:
                try:
                    parciales = int(input("Ingrese la cantidad de parciales del periodo: ").strip())
                    if parciales > 0:
                        break
                    print("Debe ser mayor a 0.")
                except ValueError:
                    print("Tipo de dato no válido, ingrese solo números enteros mayores a 0.")

        if asignaturas is None:
            asignaturas = self.SeleccionarAsignaturas()

        nuevo = Periodo(nombre, tiempoInicio, tiempoFin, parciales, asignaturas)
        GestorAcademico.periodos[nuevo.nombre] = nuevo
        GestorAcademico.guardarPeriodos()
        Eventos.notificar("Crear periodo", f"Periodo: {nombre}")
        return nuevo

    def ActualizarPeriodo(self, nombre, tiempoInicio, tiempoFin, parciales):
        gestor = self.gestor
        periodo = gestor.buscarPeriodo(nombre)
        if periodo is None:
            raise ValueError("No se encontró el período indicado.")

        try:
            inicio = Periodo.ConvertirFecha(tiempoInicio)
            fin = Periodo.ConvertirFecha(tiempoFin)
            if inicio.strftime("%d/%m/%Y") != tiempoInicio or fin.strftime("%d/%m/%Y") != tiempoFin:
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError("Ingresa fechas válidas con formato dd/mm/aaaa.")
        if fin <= inicio:
            raise ValueError("La fecha final debe ser posterior a la inicial.")
        if type(parciales) is not int or not 1 <= parciales <= 20:
            raise ValueError("Ingresa entre 1 y 20 parciales.")

        anteriores = (periodo.tiempoInicio, periodo.tiempoFin, periodo.parciales)
        periodo.TiempoInicio = tiempoInicio
        periodo.TiempoFin = tiempoFin
        periodo.Parciales = parciales
        try:
            gestor.guardarPeriodos()
        except Exception:
            periodo.TiempoInicio, periodo.TiempoFin, periodo.Parciales = anteriores
            raise
        Eventos.notificar("Actualizar periodo", f"Periodo: {periodo.nombre}")
        return periodo

    def EditarPeriodo(self, nombre=None):
        GestorAcademico = self.gestor

        if not GestorAcademico.periodos:
            print("No hay periodos registrados en el sistema.")
            return False

        lista_periodos = list(GestorAcademico.periodos.values())
        if nombre is None:
            print("\nPeriodos registrados:")
            for idx, item in enumerate(lista_periodos, 1):
                print(f"  {idx}. {item.nombre} ({item.tiempoInicio} - {item.tiempoFin})")
            entrada = input("Ingrese el número o nombre del periodo a editar: ").strip()
            if entrada.isdigit() and 1 <= int(entrada) <= len(lista_periodos):
                periodo = lista_periodos[int(entrada) - 1]
            else:
                periodo = GestorAcademico.buscarPeriodo(entrada)
        else:
            periodo = GestorAcademico.buscarPeriodo(nombre)

        if not periodo:
            print("No se encontró el periodo indicado.")
            return False

        editado = False
        while True:
            asigs_txt = ", ".join(a.nombre for a in periodo.asignaturas) or "Ninguna"
            print(f"\n--- Editando periodo '{periodo.nombre}' ---")
            print(f"  1. Nombre          : {periodo.nombre}")
            print(f"  2. Fecha de inicio : {periodo.tiempoInicio}")
            print(f"  3. Fecha de fin    : {periodo.tiempoFin}")
            print(f"  4. Parciales       : {periodo.parciales}")
            print(f"  5. Asignaturas     : {asigs_txt}")
            print("  0. Volver")
            op = input("¿Qué desea editar?: ").strip()

            match op:
                case "1":
                    nuevoNombre = input(f"Ingrese el nuevo nombre para '{periodo.nombre}': ").strip()
                    if not nuevoNombre:
                        print("El nombre no puede estar vacío.")
                        continue
                    otro = GestorAcademico.buscarPeriodo(nuevoNombre)
                    if otro and otro is not periodo:
                        print(f"El periodo '{nuevoNombre}' ya existe en el sistema.")
                        continue
                    GestorAcademico.periodos.pop(periodo.nombre, None)
                    periodo.nombre = nuevoNombre
                    GestorAcademico.periodos[periodo.nombre] = periodo
                    GestorAcademico.guardarPeriodos()
                    editado = True
                    print("Nombre del periodo actualizado.")
                case "2":
                    nuevoInicio = self.PedirFecha("Ingrese la nueva fecha de inicio (dd/mm/aaaa): ")
                    if Periodo.ConvertirFecha(nuevoInicio) >= Periodo.ConvertirFecha(periodo.tiempoFin):
                        print(f"La fecha de inicio debe ser anterior a la fecha de fin actual ({periodo.tiempoFin}).")
                        continue
                    periodo.tiempoInicio = nuevoInicio
                    GestorAcademico.guardarPeriodos()
                    editado = True
                    print("Fecha de inicio actualizada.")
                case "3":
                    nuevoFin = self.PedirFecha("Ingrese la nueva fecha de fin (dd/mm/aaaa): ")
                    if Periodo.ConvertirFecha(nuevoFin) <= Periodo.ConvertirFecha(periodo.tiempoInicio):
                        print(f"La fecha de fin debe ser posterior a la fecha de inicio actual ({periodo.tiempoInicio}).")
                        continue
                    periodo.tiempoFin = nuevoFin
                    GestorAcademico.guardarPeriodos()
                    editado = True
                    print("Fecha de fin actualizada.")
                case "4":
                    try:
                        nuevosParciales = int(input("Ingrese la nueva cantidad de parciales: ").strip())
                        if nuevosParciales <= 0:
                            raise ValueError
                    except ValueError:
                        print("Ingrese un número entero mayor a 0.")
                        continue
                    periodo.parciales = nuevosParciales
                    GestorAcademico.guardarPeriodos()
                    editado = True
                    print("Cantidad de parciales actualizada.")
                case "5":
                    if self._editarAsignaturasPeriodo(periodo):
                        GestorAcademico.guardarPeriodos()
                        editado = True
                case "0":
                    break
                case _:
                    print("Opción no válida.")

        return editado

    def _editarAsignaturasPeriodo(self, periodo):
        GestorAcademico = self.gestor

        cambio = False
        while True:
            print(f"\nAsignaturas actuales en '{periodo.nombre}':")
            if not periodo.asignaturas:
                print("  (Ninguna)")
            else:
                for idx, a in enumerate(periodo.asignaturas, 1):
                    print(f"  {idx}. {a.nombre}")
            print("1. Agregar asignatura")
            print("2. Quitar asignatura")
            print("3. Reemplazar todas las asignaturas")
            print("0. Volver")
            op = input("Opción: ").strip()

            match op:
                case "1":
                    disponibles = list(GestorAcademico.asignaturas.values())
                    if not disponibles:
                        print("No hay asignaturas registradas.")
                        continue
                    print("\nAsignaturas disponibles:")
                    for idx, a in enumerate(disponibles, 1):
                        print(f"  {idx}. {a.nombre}")
                    sel = input("Número o nombre de la asignatura a agregar: ").strip()
                    elegida = (
                        disponibles[int(sel) - 1]
                        if sel.isdigit() and 1 <= int(sel) <= len(disponibles)
                        else GestorAcademico.buscarAsignatura(sel)
                    )
                    if not elegida:
                        print("Asignatura no encontrada.")
                        continue
                    if periodo.agregarAsignatura(elegida):
                        cambio = True
                        print(f"Asignatura '{elegida.nombre}' agregada.")
                    else:
                        print("Esa asignatura ya pertenece al periodo.")
                case "2":
                    if not periodo.asignaturas:
                        print("No hay asignaturas para quitar.")
                        continue
                    sel = input("Número o nombre de la asignatura a quitar: ").strip()
                    if sel.isdigit() and 1 <= int(sel) <= len(periodo.asignaturas):
                        objetivo = periodo.asignaturas[int(sel) - 1].nombre
                    else:
                        objetivo = sel
                    if periodo.quitarAsignatura(objetivo):
                        cambio = True
                        print(f"Asignatura '{objetivo}' quitada del periodo.")
                    else:
                        print("No se encontró esa asignatura en el periodo.")
                case "3":
                    periodo.asignaturas = self.SeleccionarAsignaturas()
                    cambio = True
                case "0":
                    break
                case _:
                    print("Opción no válida.")
        return cambio

    def EliminarPeriodo(self, nombre=None):
        GestorAcademico = self.gestor
        if nombre is None:
            nombre = input("Ingrese el nombre del periodo a eliminar: ").strip()
        Eventos.notificar("Eliminar periodo", f"Periodo: {nombre}")
        return GestorAcademico.eliminarPeriodo(nombre)