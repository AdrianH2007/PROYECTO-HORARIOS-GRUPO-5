from Persistencia import GestorHorario, GestorAula, GestorAcademico
from Clases import Usuario
from Clases.Aula import Aula
from Clases.AulaPractica import AulaPractica
from Clases.asignaturas import Asignatura, normalizar_dia
from Clases.Cursos import Curso
from Clases.Docente import Docente
from Clases.Horarios import Horario
from Clases.JornadaAcademica import JornadaAcademica
from Clases.periodo import Periodo
from Clases.FachadaAcademica import FachadaAcademica, IFachadaAcademica


class CoordinadorAcademico(Usuario.Usuario):
    def __init__(self, usuario, contrasena, fachada: IFachadaAcademica | None = None):
        super().__init__(usuario, contrasena, rol="Coordinador")
        self.gestor = GestorHorario(self.usuario)
        self._fachada = (fachada if fachada is not None else FachadaAcademica(self.gestor))

    def _alIniciarSesion(self):
        self._fachada.cargarDatosAcademicos()

    def cerrarSesion(self):
        self.sesionActiva = False
        print("Sesión cerrada correctamente.")
        return True

    def _requiereSesion(self):
        if not self.sesionActiva:
            print("Debe iniciar sesión como Coordinador para realizar esta acción.")
            return False

        self._fachada.prepararDatosAcademicos()
        return True

    # ---------------- GESTIÓN UNIFICADA DE INSTANCIAS (UML: + ingresarDatos()) ----------------

    def ingresarDatos(self):
        if not self._requiereSesion():
            return False

        while True:
            print("\n===== GESTIÓN DE DATOS ACADÉMICOS (COORDINADOR) =====")
            print("1. Periodos académicos")
            print("2. Asignaturas")
            print("3. Cursos")
            print("4. Docentes")
            print("5. Jornadas académicas")
            print("6. Aulas y Aulas Prácticas")
            print("0. Volver al menú principal")
            opcion = input("Seleccione una opción: ").strip()

            match opcion:
                case "1":
                    self._menuPeriodos()
                case "2":
                    self._menuAsignaturas()
                case "3":
                    self._menuCursos()
                case "4":
                    self._menuDocentes()
                case "5":
                    self._menuJornadas()
                case "6":
                    self._menuAulas()
                case "0":
                    return True
                case _:
                    print("Opción no válida.")

    @staticmethod
    def _seleccionar(elementos, titulo, texto_fn, buscar_fn):
        lista = list(elementos)
        if not lista:
            print(f"No hay elementos disponibles en {titulo}.")
            return None
        print(f"\n{titulo}:")
        for idx, item in enumerate(lista, 1):
            print(f"  {idx}. {texto_fn(item)}")
        entrada = input("Ingrese el número o nombre: ").strip()
        if entrada.isdigit() and 1 <= int(entrada) <= len(lista):
            return lista[int(entrada) - 1]
        return buscar_fn(entrada)

    def _menuPeriodos(self):
        while True:
            print("\n--- Periodos Académicos ---")
            print("1. Listar periodos")
            print("2. Registrar nuevo periodo")
            print("3. Editar periodo")
            print("4. Eliminar periodo")
            print("5. Agregar asignatura a un periodo")
            print("0. Volver")
            op = input("Opción: ").strip()

            match op:
                case "1":
                    if not GestorAcademico.periodos:
                        print("No hay periodos registrados.")
                    for p in GestorAcademico.periodos.values():
                        print(f"- {p}")
                case "2":
                    Periodo("", "", "", 1).asignarPeriodo()
                case "3":
                    Periodo("", "", "", 1).editarPeriodo()
                case "4":
                    p = self._seleccionar(
                        GestorAcademico.periodos.values(),
                        "Periodos registrados",
                        lambda x: f"{x.nombre} ({x.tiempoInicio} - {x.tiempoFin})",
                        GestorAcademico.buscarPeriodo,
                    )
                    if p:
                        GestorAcademico.eliminarPeriodo(p.nombre)
                    else:
                        print("Periodo no encontrado.")
                case "5":
                    p = self._seleccionar(
                        GestorAcademico.periodos.values(),
                        "Periodos registrados",
                        lambda x: x.nombre,
                        GestorAcademico.buscarPeriodo,
                    )
                    if not p:
                        print("Periodo no encontrado.")
                        continue
                    a = self._seleccionar(
                        GestorAcademico.asignaturas.values(),
                        "Asignaturas disponibles",
                        lambda x: x.nombre,
                        GestorAcademico.buscarAsignatura,
                    )
                    if not a:
                        print("Asignatura no encontrada.")
                        continue
                    if p.agregarAsignatura(a):
                        GestorAcademico.guardarPeriodos()
                        print(f"Asignatura '{a.nombre}' agregada al periodo '{p.nombre}'.")
                    else:
                        print("La asignatura ya estaba en ese periodo.")
                case "0":
                    break
                case _:
                    print("Opción no válida.")

    def _menuAsignaturas(self):
        while True:
            print("\n--- Asignaturas ---")
            print("1. Listar asignaturas")
            print("2. Registrar asignatura")
            print("3. Consultar asignatura")
            print("4. Editar / actualizar asignatura")
            print("5. Eliminar asignatura")
            print("6. Asignar docente a asignatura")
            print("7. Asignar jornada académica a asignatura")
            print("8. Asignar curso(s) a asignatura")
            print("9. Quitar curso de asignatura")
            print("0. Volver")
            op = input("Opción: ").strip()

            match op:
                case "1":
                    if not GestorAcademico.asignaturas:
                        print("No hay asignaturas registradas.")
                    for a in GestorAcademico.asignaturas.values():
                        print(f"- {a}")
                case "2":
                    Asignatura("", 0).registrarAsignatura()
                case "3":
                    Asignatura.consultarAsignatura()
                case "4":
                    asig = self._seleccionar(
                        GestorAcademico.asignaturas.values(),
                        "Asignaturas registradas",
                        lambda x: x.nombre,
                        GestorAcademico.buscarAsignatura,
                    )
                    if asig:
                        asig.editarAsignatura()
                    else:
                        print("Asignatura no encontrada.")
                case "5":
                    asig = self._seleccionar(
                        GestorAcademico.asignaturas.values(),
                        "Asignaturas registradas",
                        lambda x: x.nombre,
                        GestorAcademico.buscarAsignatura,
                    )
                    if asig:
                        GestorAcademico.eliminarAsignatura(asig.nombre)
                    else:
                        print("Asignatura no encontrada.")
                case "6":
                    asig = self._seleccionar(
                        GestorAcademico.asignaturas.values(),
                        "Asignaturas registradas",
                        lambda x: x.nombre,
                        GestorAcademico.buscarAsignatura,
                    )
                    if not asig:
                        print("Asignatura no encontrada.")
                        continue
                    doc = self._seleccionar(
                        GestorAcademico.docentes.values(),
                        "Docentes disponibles",
                        lambda x: x.nombre,
                        GestorAcademico.buscarDocente,
                    )
                    if not doc:
                        print("Docente no encontrado. Regístrelo primero en Docentes.")
                        continue
                    asig.asignarDocentes(doc)
                    GestorAcademico.guardarTodo()
                    print(f"Docente '{doc.nombre}' asignado a '{asig.nombre}'.")
                case "7":
                    asig = self._seleccionar(
                        GestorAcademico.asignaturas.values(),
                        "Asignaturas registradas",
                        lambda x: x.nombre,
                        GestorAcademico.buscarAsignatura,
                    )
                    if not asig:
                        print("Asignatura no encontrada.")
                        continue
                    j_inst = self._seleccionar(
                        GestorAcademico.jornadas,
                        "Jornadas disponibles",
                        lambda x: str(x),
                        GestorAcademico.buscarJornada,
                    )
                    if not j_inst:
                        print("Jornada no encontrada.")
                        continue
                    asig.agruparJornada(j_inst)
                    GestorAcademico.guardarAsignaturas()
                    print(f"Jornada '{j_inst.horaClase}' asociada a '{asig.nombre}'.")
                case "8":
                    asig = self._seleccionar(
                        GestorAcademico.asignaturas.values(),
                        "Asignaturas registradas",
                        lambda x: x.nombre,
                        GestorAcademico.buscarAsignatura,
                    )
                    if not asig:
                        print("Asignatura no encontrada.")
                        continue
                    lista_cursos = list(GestorAcademico.cursos.values())
                    if not lista_cursos:
                        print("No hay cursos registrados. Regístrelos primero en el menú Cursos.")
                        continue
                    print(f"\nCursos disponibles (para asignar a '{asig.nombre}'):")
                    for idx, c in enumerate(lista_cursos, 1):
                        print(f"  {idx}. {c.nombre} ({c.cantidadEstudiantes} est.)")
                    entrada = input("Ingrese número(s) separados por coma (ej. 1,2), 'todos' o el nombre del curso: ").strip()
                    if entrada.lower() == "todos":
                        seleccionados = lista_cursos
                    elif all(part.strip().isdigit() for part in entrada.split(",") if part.strip()):
                        seleccionados = []
                        for part in entrada.split(","):
                            part = part.strip()
                            if part and 1 <= int(part) <= len(lista_cursos):
                                seleccionados.append(lista_cursos[int(part) - 1])
                    else:
                        c_inst = GestorAcademico.buscarCurso(entrada)
                        seleccionados = [c_inst] if c_inst else []

                    if not seleccionados:
                        print("No se seleccionó ningún curso válido.")
                        continue
                    for curso in seleccionados:
                        asig.asignarCurso(curso)
                    GestorAcademico.guardarCursos()
                    nombres_c = ", ".join(c.nombre for c in seleccionados)
                    print(f"Curso(s) [{nombres_c}] asignado(s) a '{asig.nombre}'.")
                case "9":
                    asig = self._seleccionar(
                        GestorAcademico.asignaturas.values(),
                        "Asignaturas registradas",
                        lambda x: x.nombre,
                        GestorAcademico.buscarAsignatura,
                    )
                    if not asig:
                        print("Asignatura no encontrada.")
                        continue
                    if not asig.cursos:
                        print(f"La asignatura '{asig.nombre}' no tiene cursos asignados.")
                        continue
                    curso = self._seleccionar(
                        asig.cursos,
                        f"Cursos asignados a '{asig.nombre}'",
                        lambda x: x.nombre,
                        GestorAcademico.buscarCurso,
                    )
                    if not curso:
                        print("Curso no encontrado.")
                        continue
                    asig.cursos = [c for c in asig.cursos if c.nombre.lower() != curso.nombre.lower()]
                    curso.quitarAsignatura(asig.nombre)
                    GestorAcademico.guardarCursos()
                    print(f"Curso '{curso.nombre}' quitado de '{asig.nombre}'.")
                case "0":
                    break
                case _:
                    print("Opción no válida.")

    def _menuCursos(self):
        while True:
            print("\n--- Cursos ---")
            print("1. Listar cursos")
            print("2. Registrar curso")
            print("3. Editar curso")
            print("4. Eliminar curso")
            print("5. Asignar asignatura a curso")
            print("0. Volver")
            op = input("Opción: ").strip()

            match op:
                case "1":
                    if not GestorAcademico.cursos:
                        print("No hay cursos registrados.")
                    for c in GestorAcademico.cursos.values():
                        print(f"- {c}")
                case "2":
                    nombre = input("Nombre del curso (ej. Software 3ro A): ").strip()
                    if not nombre:
                        print("El nombre es obligatorio.")
                        continue
                    if GestorAcademico.buscarCurso(nombre):
                        print("Ya existe un curso con ese nombre.")
                        continue
                    carrera = input("Carrera (ej. Software): ").strip() or "Software"
                    nivel = input("Nivel/Semestre (ej. 3): ").strip() or "1"
                    paralelo = input("Paralelo (ej. A): ").strip().upper() or "A"
                    curso = Curso(nombre, 1, nivel, paralelo=paralelo, carrera=carrera)
                    curso.ingresarCapacidad()
                    GestorAcademico.cursos[curso.nombre] = curso
                    GestorAcademico.guardarCursos()
                    print("Curso registrado correctamente.")
                case "3":
                    curso = self._seleccionar(
                        GestorAcademico.cursos.values(),
                        "Cursos registrados",
                        lambda x: x.nombre,
                        GestorAcademico.buscarCurso,
                    )
                    if not curso:
                        print("Curso no encontrado.")
                        continue
                    anterior = curso.nombre
                    if curso.editarCurso():
                        if anterior != curso.nombre:
                            GestorAcademico.cursos.pop(anterior, None)
                            GestorAcademico.cursos[curso.nombre] = curso
                        GestorAcademico.guardarCursos()
                case "4":
                    curso = self._seleccionar(
                        GestorAcademico.cursos.values(),
                        "Cursos registrados",
                        lambda x: x.nombre,
                        GestorAcademico.buscarCurso,
                    )
                    if curso:
                        GestorAcademico.eliminarCurso(curso.nombre)
                    else:
                        print("Curso no encontrado.")
                case "5":
                    curso = self._seleccionar(
                        GestorAcademico.cursos.values(),
                        "Cursos registrados",
                        lambda x: x.nombre,
                        GestorAcademico.buscarCurso,
                    )
                    if not curso:
                        print("Curso no encontrado.")
                        continue
                    asig = self._seleccionar(
                        GestorAcademico.asignaturas.values(),
                        "Asignaturas disponibles",
                        lambda x: x.nombre,
                        GestorAcademico.buscarAsignatura,
                    )
                    if not asig:
                        print("Asignatura no encontrada.")
                        continue
                    curso.asignarCurso(asig)
                    GestorAcademico.guardarCursos()
                case "0":
                    break
                case _:
                    print("Opción no válida.")

    def _menuDocentes(self):
        while True:
            print("\n--- Docentes ---")
            print("1. Listar docentes")
            print("2. Registrar docente")
            print("3. Editar nombre de docente")
            print("4. Eliminar docente")
            print("5. Asignar asignatura a docente (impartirAsignatura)")
            print("0. Volver")
            op = input("Opción: ").strip()

            match op:
                case "1":
                    if not GestorAcademico.docentes:
                        print("No hay docentes registrados.")
                    for d in GestorAcademico.docentes.values():
                        print(f"- {d}")
                case "2":
                    nombre = input("Nombre completo del docente: ").strip()
                    if not nombre:
                        print("El nombre es obligatorio.")
                        continue
                    if GestorAcademico.buscarDocente(nombre):
                        print("Ese docente ya existe.")
                        continue
                    doc = Docente(nombre)
                    GestorAcademico.docentes[doc.nombre] = doc
                    GestorAcademico.guardarDocentes()
                    print(f"Docente '{doc.nombre}' registrado correctamente.")
                case "3":
                    nombre = input("Nombre del docente a editar: ").strip()
                    doc = GestorAcademico.buscarDocente(nombre)
                    if not doc:
                        print("Docente no encontrado.")
                        continue
                    nuevo = input("Nuevo nombre del docente: ").strip()
                    if not nuevo:
                        print("El nombre no puede estar vacío.")
                        continue
                    if GestorAcademico.buscarDocente(nuevo) and nuevo.lower() != doc.nombre.lower():
                        print("Ya existe otro docente con ese nombre.")
                        continue
                    GestorAcademico.docentes.pop(doc.nombre, None)
                    doc.nombre = nuevo
                    GestorAcademico.docentes[doc.nombre] = doc
                    GestorAcademico.guardarDocentes()
                    print("Docente actualizado correctamente.")
                case "4":
                    nombre = input("Nombre del docente a eliminar: ").strip()
                    GestorAcademico.eliminarDocente(nombre)
                case "5":
                    nom_d = input("Nombre del docente: ").strip()
                    doc = GestorAcademico.buscarDocente(nom_d)
                    if not doc:
                        print("Docente no encontrado.")
                        continue
                    nom_a = input("Nombre de la asignatura: ").strip()
                    asig = GestorAcademico.buscarAsignatura(nom_a)
                    if not asig:
                        print("Asignatura no encontrada.")
                        continue
                    doc.impartirAsignatura(asig)
                    GestorAcademico.guardarDocentes()
                    print(f"El docente '{doc.nombre}' ahora imparte '{asig.nombre}'.")
                case "0":
                    break
                case _:
                    print("Opción no válida.")

    def _menuJornadas(self):
        while True:
            print("\n--- Jornadas Académicas ---")
            print("1. Listar jornadas")
            print("2. Registrar jornada")
            print("3. Editar hora de clase")
            print("4. Eliminar jornada")
            print("0. Volver")
            op = input("Opción: ").strip()

            match op:
                case "1":
                    if not GestorAcademico.jornadas:
                        print("No hay jornadas registradas.")
                    for idx, j in enumerate(GestorAcademico.jornadas, 1):
                        print(f"  {idx}. {j}")
                case "2":
                    hora = input("Ingrese el rango horario (HH:MM-HH:MM): ").strip()
                    if not JornadaAcademica.validarFormatoHoraClase(hora):
                        print("Formato inválido.")
                        continue
                    if GestorAcademico.buscarJornada(hora):
                        print("Esa jornada ya existe.")
                        continue
                    turno = input("Turno (Enter para inferir automáticamente): ").strip() or None
                    j = JornadaAcademica(hora, turno)
                    GestorAcademico.jornadas.append(j)
                    GestorAcademico.guardarJornadas()
                    print(f"Jornada '{j}' registrada correctamente.")
                case "3":
                    hora = input("Ingrese la jornada a editar (ej. 07:00-09:00): ").strip()
                    j = GestorAcademico.buscarJornada(hora)
                    if not j:
                        print("Jornada no encontrada.")
                        continue
                    if j.editarHoraClase():
                        GestorAcademico.guardarJornadas()
                        GestorAcademico.guardarAsignaturas()
                case "4":
                    hora = input("Ingrese la jornada a eliminar (ej. 07:00-09:00): ").strip()
                    GestorAcademico.eliminarJornada(hora)
                case "0":
                    break
                case _:
                    print("Opción no válida.")

    def _menuAulas(self):
        while True:
            print("\n--- Aulas y Aulas Prácticas ---")
            print("1. Listar todas las aulas")
            print("2. Registrar aula (Teórica o Práctica)")
            print("3. Consultar aula")
            print("4. Editar aula")
            print("5. Eliminar aula")
            print("6. Verificar capacidad para un curso")
            print("0. Volver")
            op = input("Opción: ").strip()

            match op:
                case "1":
                    aulas = GestorAula.obtenerTodas()
                    if not aulas:
                        print("No hay aulas registradas.")
                    for a in aulas:
                        print(f"- {a.descripcion()}")
                case "2":
                    Aula.registrarAula()
                case "3":
                    Aula.consultarAula()
                case "4":
                    Aula.editarAula()
                case "5":
                    Aula.eliminarAula()
                case "6":
                    nom_a = input("Nombre del aula: ").strip()
                    aula = GestorAula.buscarPorNombre(nom_a)
                    if not aula:
                        print("Aula no encontrada.")
                        continue
                    try:
                        cant = int(input("Cantidad de estudiantes: ").strip())
                    except ValueError:
                        print("Cantidad inválida.")
                        continue
                    apto = aula.verificarCapacidad(cant)
                    print(
                        f"El aula '{aula.nombre}' {'SÍ' if apto else 'NO'} tiene capacidad "
                        f"para {cant} estudiantes."
                    )
                case "0":
                    break
                case _:
                    print("Opción no válida.")

    # ---------------- GENERACIÓN DE HORARIOS DESDE TODAS LAS INSTANCIAS ----------------

    def generarHorarios(self, nombre_periodo=None, asignaturas_seleccionadas=None, mostrarEnConsola=True):
        # Resultado de la última generación (lo lee la interfaz gráfica)
        self.ultimasAdvertencias = []
        self.ultimosBloques = 0

        if not self._requiereSesion():
            return False

        if not GestorAcademico.periodos:
            print("No hay periodos académicos registrados. Registre uno primero.")
            return False

        if nombre_periodo is None:
            print("\nPeriodos guardados:")
            lista_periodos = list(GestorAcademico.periodos.values())
            for idx, p in enumerate(lista_periodos, 1):
                print(f"  {idx}. {p.nombre} ({p.tiempoInicio} - {p.tiempoFin}) | {len(p.asignaturas)} asignaturas")
            sel = input("Seleccione el número o nombre del periodo para generar horarios: ").strip()
            if sel.isdigit() and 1 <= int(sel) <= len(lista_periodos):
                periodo = lista_periodos[int(sel) - 1]
            else:
                periodo = GestorAcademico.buscarPeriodo(sel)
        else:
            periodo = GestorAcademico.buscarPeriodo(nombre_periodo)

        if not periodo:
            print("Periodo no encontrado.")
            return False

        base_asignaturas = list(periodo.asignaturas) if periodo.asignaturas else list(GestorAcademico.asignaturas.values())
        if not base_asignaturas:
            print(f"El periodo '{periodo.nombre}' no tiene asignaturas asociadas.")
            return False

        if asignaturas_seleccionadas is not None:
            asignaturas_a_generar = []
            for item in asignaturas_seleccionadas:
                if hasattr(item, "nombre"):
                    asignaturas_a_generar.append(item)
                else:
                    encontrada = GestorAcademico.buscarAsignatura(str(item))
                    if encontrada:
                        asignaturas_a_generar.append(encontrada)
        elif nombre_periodo is None:
            print(f"\nAsignaturas disponibles en el periodo '{periodo.nombre}':")
            for idx, a in enumerate(base_asignaturas, 1):
                tipo_txt = "Práctica" if a.requierePractica else "Teórica"
                print(f"  {idx}. {a.nombre} ({tipo_txt})")
            entrada_asig = input(
                "Seleccione con qué asignaturas generar el horario (ej. 1,2,3 o 'todas' / Enter para todas): "
            ).strip()
            if not entrada_asig or entrada_asig.lower() == "todas":
                asignaturas_a_generar = base_asignaturas
            elif all(p.strip().isdigit() for p in entrada_asig.split(",") if p.strip()):
                asignaturas_a_generar = []
                for p in entrada_asig.split(","):
                    p = p.strip()
                    if p and 1 <= int(p) <= len(base_asignaturas):
                        elegida = base_asignaturas[int(p) - 1]
                        if elegida not in asignaturas_a_generar:
                            asignaturas_a_generar.append(elegida)
            else:
                asignaturas_a_generar = []
                for nom in entrada_asig.split(","):
                    elegida = GestorAcademico.buscarAsignatura(nom.strip())
                    if elegida and elegida not in asignaturas_a_generar:
                        asignaturas_a_generar.append(elegida)
        else:
            asignaturas_a_generar = base_asignaturas

        if not asignaturas_a_generar:
            print("No se seleccionó ninguna asignatura válida.")
            return False

        aulas_teoricas = GestorAula.obtenerTeoricas()
        aulas_practicas = GestorAula.obtenerPracticas()
        if not aulas_teoricas and not aulas_practicas:
            print("No hay aulas registradas en el sistema.")
            return False

        if not GestorAcademico.jornadas:
            print("No hay jornadas académicas registradas en el sistema.")
            return False

        dias_semana = list(GestorHorario.DIAS)
        nuevos_horarios = []
        advertencias = []
        cursos_procesados = {}

        def hay_conflicto(curso_obj, docente_obj, aula_obj, dia, jornada_obj):
            i1, f1 = jornada_obj.enMinutos()
            for h in nuevos_horarios:
                if h.dia != dia or h.estado == "libre":
                    continue
                i2, f2 = h.jornada.enMinutos()
                if not (i1 < f2 and i2 < f1):
                    continue
                if h.nombreDocente == docente_obj.nombre:
                    return True
                if h.nombreAula == aula_obj.nombre:
                    return True
                if h.curso and h.curso.nombre == curso_obj.nombre:
                    return True
            return False

        def curso_ya_tiene_asignatura_en_dia(curso_obj, asig_obj, dia):
            return any(
                h.dia == dia
                and h.estado != "libre"
                and h.curso
                and h.curso.nombre == curso_obj.nombre
                and h.nombreAsignatura == asig_obj.nombre
                for h in nuevos_horarios
            )

        def aulas_candidatas_para(asig_obj, curso_obj):
            if asig_obj.requierePractica:
                candidatas = [a for a in aulas_practicas if a.verificarCapacidad(curso_obj.cantidadEstudiantes)]
                candidatas.sort(key=lambda a: a.cantidadEquipos)
                return candidatas
            teoricas = [a for a in aulas_teoricas if a.verificarCapacidad(curso_obj.cantidadEstudiantes)]
            practicas = [a for a in aulas_practicas if a.verificarCapacidad(curso_obj.cantidadEstudiantes)]
            teoricas.sort(key=lambda a: a.cantidadSillas)
            practicas.sort(key=lambda a: a.cantidadSillas)
            return teoricas + practicas

        def jornadas_ordenadas_para(asig_obj, curso_obj):
            base = list(asig_obj.jornadas) if asig_obj.jornadas else list(GestorAcademico.jornadas)
            paralelo_idx = ord(curso_obj.paralelo[0]) - 65 if curso_obj.paralelo else 0
            turno_pref = "Matutina" if paralelo_idx % 2 == 0 else "Vespertina"
            preferidas = [j for j in base if j.turno == turno_pref]
            otras = [j for j in base if j.turno != turno_pref]
            return preferidas + otras

        for asig in asignaturas_a_generar:
            asig.horarios.clear()

            cursos_asig = list(asig.cursos)
            if not cursos_asig:
                cursos_asig = [
                    c for c in GestorAcademico.cursos.values()
                    if any(a.nombre.lower() == asig.nombre.lower() for a in c.asignaturas)
                ]
            if not cursos_asig:
                advertencias.append(f"'{asig.nombre}' omitida: no tiene cursos asociados.")
                continue

            if not asig.docentes:
                advertencias.append(f"'{asig.nombre}' omitida: no tiene docente asignado.")
                continue

            dias_objetivo = [normalizar_dia(d) for d in asig.dias if normalizar_dia(d)]
            if not dias_objetivo:
                num_sesiones = max(1, min(5, asig.cantidadHoras // 2)) if asig.cantidadHoras <= 10 else 2
                dias_objetivo = dias_semana[:num_sesiones]

            for idx_c, curso in enumerate(cursos_asig):
                cursos_procesados[curso.nombre] = curso
                docente = asig.docentes[idx_c % len(asig.docentes)]
                aulas_aptas = aulas_candidatas_para(asig, curso)
                if not aulas_aptas:
                    tipo_req = "práctica (equipos y sillas)" if asig.requierePractica else "teórica/práctica (sillas)"
                    advertencias.append(
                        f"'{asig.nombre}' para '{curso.nombre}' ({curso.cantidadEstudiantes} est.) sin aula {tipo_req} con capacidad suficiente."
                    )
                    continue

                jornadas_asig = jornadas_ordenadas_para(asig, curso)

                for dia in dias_objetivo:
                    asignado = False
                    orden_dias = [dia] + [d for d in dias_semana if d != dia]
                    for dia_eval in orden_dias:
                        if curso_ya_tiene_asignatura_en_dia(curso, asig, dia_eval):
                            continue
                        for jornada in jornadas_asig:
                            for aula in aulas_aptas:
                                if not hay_conflicto(curso, docente, aula, dia_eval, jornada):
                                    h_obj = Horario(
                                        self.gestor.contadorID,
                                        self.nombreUsuario,
                                        curso.carrera,
                                        asig,
                                        curso.nivel,
                                        curso.paralelo,
                                        dia_eval,
                                        jornada,
                                        docente,
                                        aula,
                                        periodo=periodo,
                                        curso=curso,
                                    )
                                    self.gestor.contadorID += 1
                                    nuevos_horarios.append(h_obj)
                                    asig.asignarHorarios(h_obj)
                                    asignado = True
                                    break
                            if asignado:
                                break
                        if asignado:
                            break

                    if not asignado:
                        advertencias.append(
                            f"No se pudo ubicar una sesión de '{asig.nombre}' ({curso.nombre}) por cruce de docente/aula/curso."
                        )

        if not nuevos_horarios:
            self.ultimasAdvertencias = list(advertencias)
            print("\nNo se pudo generar ningún horario.")
            for adv in advertencias:
                print(f"  - {adv}")
            return False

        # Crea bloques con estado 'libre' (y su propio ID) en los días sin clases de cada curso
        for curso in cursos_procesados.values():
            dias_con_clase = {
                h.dia for h in nuevos_horarios if h.curso and h.curso.nombre == curso.nombre
            }
            for dia in dias_semana:
                if dia not in dias_con_clase:
                    h_libre = Horario(
                        self.gestor.contadorID,
                        self.nombreUsuario,
                        curso.carrera,
                        "",
                        curso.nivel,
                        curso.paralelo,
                        dia,
                        None,
                        None,
                        None,
                        periodo=periodo,
                        curso=curso,
                    )
                    h_libre.estado = "libre"
                    self.gestor.contadorID += 1
                    nuevos_horarios.append(h_libre)

        # Ordena por Curso -> Día (Lunes a Viernes) -> Hora de inicio y reasigna IDs en ese orden
        nuevos_horarios.sort(
            key=lambda h: (
                h.nombreCurso,
                dias_semana.index(h.dia) if h.dia in dias_semana else 99,
                h.horaInicio,
            )
        )
        max_id_otros = 0
        for dia_l in self.gestor.horarios.values():
            for h_dict in dia_l:
                if h_dict.get("periodo", "") != periodo.nombre and str(h_dict.get("id", "")).isdigit():
                    max_id_otros = max(max_id_otros, int(h_dict["id"]))
        for h_dict in self.gestor.horariosEliminados:
            if str(h_dict.get("id", "")).isdigit():
                max_id_otros = max(max_id_otros, int(h_dict["id"]))

        siguiente_id = max_id_otros + 1
        for h_obj in nuevos_horarios:
            h_obj.id = str(siguiente_id)
            siguiente_id += 1
        self.gestor.contadorID = siguiente_id

        self.gestor.reemplazarHorariosPeriodo(periodo.nombre, nuevos_horarios)
        self.ultimasAdvertencias = list(advertencias)
        self.ultimosBloques = len([h for h in nuevos_horarios if h.estado != "libre"])
        print(f"\n¡Se generaron {len(nuevos_horarios)} bloques de horario para el periodo '{periodo.nombre}'!")
        if advertencias:
            print("Advertencias durante la generación:")
            for adv in advertencias:
                print(f"  - {adv}")
        if mostrarEnConsola:
            self.visualizarHorario(periodo_nombre=periodo.nombre)
        return True

    # ---------------- GESTIÓN DE HORARIOS (UML) ----------------

    def _asegurarBloquesLibresConId(self, nombre_horario_filtro=None):
        """Garantiza que todo día sin clases tenga un bloque 'libre' con ID asignado."""
        instancias = self.gestor.obtenerInstanciasHorario()
        todos = [h for lista in instancias.values() for h in lista]
        if not todos:
            return

        grupos = {}
        for h in todos:
            nom_h = h.nombreHorario or (f"Horario {h.nombrePeriodo}" if h.nombrePeriodo else "Horario General")
            if nombre_horario_filtro and nom_h != nombre_horario_filtro:
                continue
            c_nom = h.nombreCurso or f"{h.carrera} {h.semestre} {h.paralelo}"
            grupos.setdefault((nom_h, h.nombrePeriodo, c_nom), []).append(h)

        creo_alguno = False
        for (nom_h, p_nom, c_nom), bloques in grupos.items():
            dias_existentes = {b.dia for b in bloques}
            ref = bloques[0]
            for dia in GestorHorario.DIAS:
                if dia not in dias_existentes:
                    nuevo_id = str(self.gestor.contadorID)
                    self.gestor.contadorID += 1
                    nuevo_dict = {
                        "id": nuevo_id,
                        "nombreHorario": nom_h,
                        "periodo": p_nom,
                        "curso": ref.nombreCurso,
                        "carrera": ref.carrera,
                        "asignatura": "",
                        "docente": "",
                        "aula": "",
                        "tipoAula": "teorica",
                        "semestre": ref.semestre,
                        "nivel": ref.semestre,
                        "paralelo": ref.paralelo,
                        "horaInicio": "",
                        "horaFin": "",
                        "estado": "libre",
                    }
                    self.gestor.horarios.setdefault(dia, []).append(nuevo_dict)
                    creo_alguno = True

        if creo_alguno:
            self.gestor.guardarHorarios()

    def visualizarHorario(self, periodo_nombre=None, nombre_horario=None):
        if not self._requiereSesion():
            return False

        self._asegurarBloquesLibresConId(nombre_horario_filtro=nombre_horario)

        instancias = self.gestor.obtenerInstanciasHorario(periodo_nombre=periodo_nombre)
        todos = [h for lista in instancias.values() for h in lista]
        if nombre_horario:
            todos = [
                h for h in todos
                if (h.nombreHorario or (f"Horario {h.nombrePeriodo}" if h.nombrePeriodo else "Horario General")) == nombre_horario
            ]

        if not todos:
            print("No hay horarios registrados.")
            return {}

        agrupado = {}
        for h in todos:
            nom_h = h.nombreHorario or (f"Horario {h.nombrePeriodo}" if h.nombrePeriodo else "Horario General")
            c_nom = h.nombreCurso or f"{h.carrera} {h.semestre} {h.paralelo}"
            agrupado.setdefault(nom_h, {}).setdefault(c_nom, []).append(h)

        print("\n===== HORARIOS REGISTRADOS =====")
        for nom_h in sorted(agrupado.keys()):
            for c_nom in sorted(agrupado[nom_h].keys()):
                bloques = agrupado[nom_h][c_nom]
                print(f"\n======================================================================")
                print(f" {nom_h}  |  Curso: {c_nom}")
                print(f"======================================================================")
                for dia in GestorHorario.DIAS:
                    del_dia = sorted(
                        [b for b in bloques if b.dia == dia],
                        key=lambda x: x.horaInicio,
                    )
                    print(f"  {dia}:")
                    if not del_dia:
                        print("    (Sin clases)")
                    else:
                        for h_obj in del_dia:
                            h_obj.visualizar(incluir_dia=False)

        return self.gestor.horarios.copy()

    def modificarHorario(self, idHorario=None, cambios=None):
        if not self._requiereSesion():
            return False

        # Flujo interactivo desde el menú del Coordinador
        if idHorario is None and cambios is None:
            if not any(self.gestor.horarios.values()):
                print("No hay horarios registrados para modificar.")
                return False

            # 1. Obtener lista única de nombres de horarios disponibles
            nombres_horarios = []
            for lista in self.gestor.horarios.values():
                for h in lista:
                    nom = h.get("nombreHorario") or (
                        f"Horario {h.get('periodo')}" if h.get("periodo") else "Horario General"
                    )
                    if nom not in nombres_horarios:
                        nombres_horarios.append(nom)

            if not nombres_horarios:
                print("No hay horarios disponibles.")
                return False

            print("\n===== HORARIOS DISPONIBLES =====")
            for idx, nom in enumerate(nombres_horarios, 1):
                print(f"  {idx}. {nom}")
            print("  0. Volver")

            sel_h = input("Seleccione el número o nombre del horario a editar: ").strip()
            if sel_h == "0":
                return False

            if sel_h.isdigit() and 1 <= int(sel_h) <= len(nombres_horarios):
                nombre_elegido = nombres_horarios[int(sel_h) - 1]
            else:
                nombre_elegido = next(
                    (n for n in nombres_horarios if n.lower() == sel_h.lower()), None
                )

            if not nombre_elegido:
                print("Horario no encontrado.")
                return False

            # 2. Submenú del horario seleccionado: Editar nombre vs Asignatura / Aula / Día
            while True:
                print(f"\n--- Editando: {nombre_elegido} ---")
                print("1. Editar nombre del horario")
                print("2. Asignatura (cambiar o reordenar con sus horas)")
                print("3. Aula")
                print("4. Día")
                print("0. Volver")
                op = input("Seleccione una opción: ").strip()

                if op == "0":
                    return False

                if op == "1":
                    nuevo_nombre = input(f"Nuevo nombre para '{nombre_elegido}': ").strip()
                    if not nuevo_nombre:
                        print("El nombre no puede estar vacío.")
                        continue
                    if nuevo_nombre != nombre_elegido and any(
                        n.lower() == nuevo_nombre.lower() for n in nombres_horarios
                    ):
                        print("Ya existe otro horario con ese nombre.")
                        continue

                    actualizados = 0
                    for lista in self.gestor.horarios.values():
                        for h in lista:
                            nom_actual = h.get("nombreHorario") or (
                                f"Horario {h.get('periodo')}" if h.get("periodo") else "Horario General"
                            )
                            if nom_actual == nombre_elegido:
                                h["nombreHorario"] = nuevo_nombre
                                actualizados += 1

                    if actualizados > 0:
                        self.gestor.guardarHorarios()
                        nombres_horarios = [
                            nuevo_nombre if n == nombre_elegido else n for n in nombres_horarios
                        ]
                        nombre_elegido = nuevo_nombre
                        print(f"Nombre del horario actualizado a '{nuevo_nombre}'.")
                    continue

                if op in ("2", "3", "4"):
                    modo_mapa = {"2": "asignatura", "3": "aula", "4": "dia"}
                    modo_elegido = modo_mapa[op]

                    # 3. Muestra los bloques del horario elegido (incluyendo días sin clases con su ID)
                    self.visualizarHorario(nombre_horario=nombre_elegido)
                    id_elegido = input("\nIngrese el ID del bloque que desea editar: ").strip()

                    # Valida que el ID pertenezca al horario seleccionado
                    ids_validos = set()
                    for lista in self.gestor.horarios.values():
                        for h in lista:
                            nom_actual = h.get("nombreHorario") or (
                                f"Horario {h.get('periodo')}" if h.get("periodo") else "Horario General"
                            )
                            if nom_actual == nombre_elegido:
                                ids_validos.add(str(h["id"]))

                    if id_elegido not in ids_validos:
                        print(f"El ID '{id_elegido}' no pertenece a '{nombre_elegido}'.")
                        continue

                    horario_obj = Horario.buscar(self.nombreUsuario, id_elegido)
                    if not horario_obj:
                        print("No se encontró el horario.")
                        return False

                    exito = horario_obj.editar(modo=modo_elegido)
                    self.gestor.cargarHorarios()
                    if exito:
                        print("\n--- Horario actualizado ---")
                        self.visualizarHorario(nombre_horario=nombre_elegido)
                        return horario_obj
                    continue

                print("Opción no válida.")

        if cambios is None:
            horario_obj = Horario.buscar(self.nombreUsuario, idHorario)
            if not horario_obj:
                print("No se encontró el horario.")
                return False
            exito = horario_obj.editar()
            self.gestor.cargarHorarios()
            if exito:
                print("\n--- Horario actualizado ---")
                self.visualizarHorario(periodo_nombre=horario_obj.nombrePeriodo or None)
            return horario_obj if exito else False

        campos_permitidos = {"asignatura", "materia", "aula", "dia", "nombreHorario"}
        campos_invalidos = set(cambios.keys()) - campos_permitidos
        if campos_invalidos:
            print(
                f"Campos no permitidos en modificar horario ({', '.join(sorted(campos_invalidos))}). "
                "Solo se permite modificar asignatura, aula, día o nombreHorario."
            )
            return False

        horario_encontrado = None
        dia_actual = None
        for d, lista in self.gestor.horarios.items():
            for h in lista:
                if str(h["id"]) == str(idHorario):
                    horario_encontrado = h
                    dia_actual = d
                    break
            if horario_encontrado:
                break

        if not horario_encontrado:
            print("No se encontró el horario.")
            return False

        nuevo_dia = normalizar_dia(cambios.get("dia", dia_actual))
        if not nuevo_dia or nuevo_dia not in GestorHorario.DIAS:
            print("Día inválido.")
            return False

        nuevo_horario = horario_encontrado.copy()
        for campo, valor in cambios.items():
            if campo != "dia":
                if campo in ("asignatura", "materia"):
                    clave_asig = "materia" if "materia" in nuevo_horario else "asignatura"
                    asig_inst = GestorAcademico.buscarAsignatura(valor)
                    if not asig_inst:
                        print(f"La asignatura '{valor}' no existe.")
                        return False
                    nuevo_horario[clave_asig] = asig_inst.nombre
                    if asig_inst.docentes:
                        nuevo_horario["docente"] = asig_inst.docentes[0].nombre
                else:
                    nuevo_horario[campo] = str(valor).strip()

        nombre_asig_final = nuevo_horario.get("asignatura", nuevo_horario.get("materia", ""))
        asig_final = GestorAcademico.buscarAsignatura(nombre_asig_final)
        aula_final = GestorAula.buscarPorNombre(nuevo_horario.get("aula", ""))
        if "aula" in cambios and not aula_final:
            print(f"El aula '{nuevo_horario['aula']}' no existe.")
            return False

        if aula_final:
            nuevo_horario["tipoAula"] = aula_final.tipo
            if asig_final and asig_final.requierePractica and aula_final.tipo != "practica":
                print(f"La asignatura '{asig_final.nombre}' requiere un aula práctica.")
                return False
            curso_nom = nuevo_horario.get("curso", "")
            curso_inst = GestorAcademico.buscarCurso(curso_nom) if curso_nom else None
            if curso_inst and not aula_final.verificarCapacidad(curso_inst.cantidadEstudiantes):
                print("El aula seleccionada no cumple con la capacidad requerida por el curso.")
                return False

        if self.gestor._verificarCruce(nuevo_horario, nuevo_dia, idExcluir=idHorario):
            return False

        nuevo_horario["estado"] = "editado"
        if nuevo_dia != dia_actual:
            self.gestor.horarios[dia_actual].remove(horario_encontrado)
            horario_encontrado.update(nuevo_horario)
            self.gestor.horarios[nuevo_dia].append(horario_encontrado)
        else:
            horario_encontrado.update(nuevo_horario)

        self.gestor.guardarHorarios()
        print("Horario modificado correctamente.")
        return horario_encontrado

    # ---------------- APOYO PARA LA INTERFAZ GRÁFICA ----------------

    @staticmethod
    def nombreHorarioDe(h):
        return h.get("nombreHorario") or (
            f"Horario {h.get('periodo')}" if h.get("periodo") else "Horario General"
        )

    def obtenerNombresHorarios(self):
        nombres = []
        for lista in self.gestor.horarios.values():
            for h in lista:
                nom = self.nombreHorarioDe(h)
                if nom not in nombres:
                    nombres.append(nom)
        return nombres

    def renombrarHorario(self, nombreActual, nombreNuevo):
        """Edita el nombre de un horario (opción 1 del menú de modificar). Devuelve (exito, mensaje)."""
        if not self._requiereSesion():
            return False, "Debe iniciar sesión como Coordinador."

        nombreNuevo = str(nombreNuevo).strip()
        if not nombreNuevo:
            return False, "El nombre no puede estar vacío."

        if nombreNuevo != nombreActual and any(
            n.lower() == nombreNuevo.lower() for n in self.obtenerNombresHorarios()
        ):
            return False, "Ya existe otro horario con ese nombre."

        actualizados = 0
        for lista in self.gestor.horarios.values():
            for h in lista:
                if self.nombreHorarioDe(h) == nombreActual:
                    h["nombreHorario"] = nombreNuevo
                    actualizados += 1

        if actualizados == 0:
            return False, "No se encontró el horario."

        self.gestor.guardarHorarios()
        return True, f"Nombre del horario actualizado a '{nombreNuevo}'."

    def eliminarHorario(self, idHorario=None):
        if not self._requiereSesion():
            return False

        if idHorario is None:
            idHorario = input("Ingrese el ID del horario a eliminar (enviar a papelera): ").strip()

        for dia, lista in self.gestor.horarios.items():
            for h in lista:
                if str(h["id"]) == str(idHorario):
                    lista.remove(h)
                    h_eliminado = h.copy()
                    h_eliminado["_dia_original"] = dia
                    self.gestor.horariosEliminados.append(h_eliminado)
                    self.gestor.guardarHorarios()
                    print("Horario eliminado correctamente (puede recuperarlo luego).")
                    return True

        print("No se encontró el horario.")
        return False

    def recuperarHorario(self, idHorario=None):
        if not self._requiereSesion():
            return False

        if not self.gestor.horariosEliminados:
            print("No hay horarios eliminados para recuperar.")
            return False

        if idHorario is None:
            print("\nHorarios eliminados:")
            for h in self.gestor.horariosEliminados:
                asig = h.get("asignatura", h.get("materia", ""))
                print(f"  [{h['id']}] {h.get('_dia_original')} {h['horaInicio']}-{h['horaFin']} | {asig} | Aula: {h.get('aula')}")
            idHorario = input("Ingrese el ID del horario a recuperar: ").strip()

        horario = next((h for h in self.gestor.horariosEliminados if str(h["id"]) == str(idHorario)), None)
        if not horario:
            print("No se encontró el horario eliminado.")
            return False

        dia = horario.get("_dia_original", "Lunes")
        h_limpio = {k: v for k, v in horario.items() if k != "_dia_original"}

        if self.gestor._verificarCruce(h_limpio, dia):
            print("No se puede recuperar el horario porque genera un cruce actual.")
            return False

        self.gestor.horariosEliminados.remove(horario)
        self.gestor.horarios[dia].append(h_limpio)
        self.gestor.guardarHorarios()
        print("Horario recuperado correctamente.")
        return True

    def borrarHorario(self, idHorario=None):
        if not self._requiereSesion():
            return False

        if idHorario is None:
            idHorario = input("Ingrese el ID del horario a borrar definitivamente: ").strip()

        for dia, lista in self.gestor.horarios.items():
            for h in lista:
                if str(h["id"]) == str(idHorario):
                    lista.remove(h)
                    self.gestor.guardarHorarios()
                    print("Horario borrado definitivamente.")
                    return True

        for h in self.gestor.horariosEliminados:
            if str(h["id"]) == str(idHorario):
                self.gestor.horariosEliminados.remove(h)
                self.gestor.guardarHorarios()
                print("Horario borrado definitivamente de la papelera.")
                return True

        print("No se encontró el horario.")
        return False