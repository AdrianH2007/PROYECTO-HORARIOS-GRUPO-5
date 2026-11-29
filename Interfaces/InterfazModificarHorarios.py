import tkinter as tk
from tkinter import ttk, messagebox

from Clases.Eventos import Eventos
from Clases.Horarios import Horario
from Persistencia import GestorAcademico, GestorAula, GestorHorario
from .Componentes import BotonRedondeado, FormularioBase


class InterfazModificarHorarios:

    TODOS = "Todos los cursos"

    def __init__(self, contenedor, coordinador=None):

        self.contenedor = contenedor
        self.coordinador = coordinador

        self.verdeOscuro = "#123D40"
        self.verdeClaro = "#25877D"
        self.verdeSuave = "#DDF1EB"
        self.fondo = "#F4F8F7"
        self.blanco = "#FFFFFF"
        self.texto = "#123D40"
        self.textoSecundario = "#475569"
        self.borde = "#D4E4E0"

        self.horarioSeleccionado = None
        self.cursoSeleccionado = None

        GestorAcademico.asegurarCargado()
        GestorAula.obtenerTodas()

        if self.coordinador is not None:
            self.coordinador.gestor.cargarHorarios()

        self.crearInterfaz()
        self.cargarHorarios()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------

    def crearInterfaz(self):

        tk.Label(
            self.contenedor,
            text="Modificar horarios",
            font=("Segoe UI", 22, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenedor,
            text="Selecciona un bloque de la tabla y elige qué deseas modificar.",
            font=("Segoe UI", 11),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", pady=(5, 15))

        self.panel = tk.Frame(
            self.contenedor,
            bg=self.blanco,
            highlightbackground=self.borde,
            highlightthickness=1
        )

        self.panel.pack(fill="both", expand=True)

        self.crearFiltros()
        self.crearAcciones()
        self.crearTabla()

    def crearFiltros(self):

        barra = tk.Frame(self.panel, bg=self.blanco)
        barra.pack(fill="x", padx=15, pady=(15, 10))

        tk.Label(
            barra,
            text="Horario:",
            font=("Segoe UI", 11, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(side="left", padx=(0, 8))

        self.selectorHorario = ttk.Combobox(
            barra,
            state="readonly",
            font=("Segoe UI", 11),
            width=16
        )

        self.selectorHorario.pack(side="left", ipady=4)
        self.selectorHorario.bind("<MouseWheel>", lambda evento: "break")
        self.selectorHorario.bind("<<ComboboxSelected>>", self.cambiarHorario)

        tk.Label(
            barra,
            text="Curso:",
            font=("Segoe UI", 11, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(side="left", padx=(15, 8))

        self.selectorCurso = ttk.Combobox(
            barra,
            state="readonly",
            font=("Segoe UI", 11),
            width=16
        )

        self.selectorCurso.pack(side="left", ipady=4)
        self.selectorCurso.bind("<MouseWheel>", lambda evento: "break")
        self.selectorCurso.bind("<<ComboboxSelected>>", self.cambiarCurso)

        self.crearBoton(
            barra, "Renombrar horario", self.renombrarHorario, 160, principal=False
        ).pack(side="right")

    def crearAcciones(self):

        barra = tk.Frame(self.panel, bg=self.blanco)
        barra.pack(fill="x", padx=15, pady=(0, 5))

        self.crearBoton(
            barra, "Cambiar asignatura", self.cambiarAsignatura, 170, principal=True
        ).pack(side="left", padx=(0, 8))

        self.crearBoton(
            barra, "Cambiar aula", self.cambiarAula, 120, principal=True
        ).pack(side="left", padx=(0, 8))

        self.crearBoton(
            barra, "Cambiar día", self.cambiarDia, 120, principal=True
        ).pack(side="left", padx=(0, 8))

        self.crearBoton(
            barra, "Reordenar", self.reordenar, 110, principal=True
        ).pack(side="left")

        self.etiquetaEstado = tk.Label(
            self.panel,
            text="",
            font=("Segoe UI", 10),
            bg=self.blanco,
            fg=self.verdeClaro,
            anchor="w"
        )

        self.etiquetaEstado.pack(fill="x", padx=15, pady=(5, 5))

    def crearBoton(self, contenedor, texto, comando, ancho, principal):

        boton = BotonRedondeado(
            contenedor,
            texto=texto,
            comando=comando,
            colorFondo=self.verdeClaro if principal else self.verdeSuave,
            colorHover=self.verdeOscuro if principal else self.borde,
            colorTexto=self.blanco if principal else self.texto,
            radio=20,
            alto=38,
            alineacion="center"
        )

        boton.configure(width=ancho)

        return boton

    def crearTabla(self):

        contenedorTabla = tk.Frame(self.panel, bg=self.blanco)
        contenedorTabla.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        estilo = ttk.Style(contenedorTabla)

        estilo.configure(
            "Modificar.Treeview",
            background=self.blanco,
            foreground=self.texto,
            fieldbackground=self.blanco,
            rowheight=30,
            font=("Segoe UI", 10)
        )

        estilo.configure(
            "Modificar.Treeview.Heading",
            background=self.verdeSuave,
            foreground=self.texto,
            font=("Segoe UI", 10, "bold")
        )

        estilo.map(
            "Modificar.Treeview",
            background=[("selected", self.verdeSuave)],
            foreground=[("selected", self.texto)]
        )

        self.encabezados = {
            "id": "ID",
            "curso": "Curso",
            "dia": "Día",
            "hora": "Hora",
            "asignatura": "Asignatura",
            "docente": "Docente",
            "aula": "Aula",
            "estado": "Estado"
        }

        self.tabla = ttk.Treeview(
            contenedorTabla,
            columns=tuple(self.encabezados.keys()),
            show="headings",
            selectmode="browse",
            style="Modificar.Treeview"
        )

        anchos = {
            "id": 45,
            "curso": 120,
            "dia": 85,
            "hora": 95,
            "asignatura": 190,
            "docente": 150,
            "aula": 60,
            "estado": 80
        }

        for columna, titulo in self.encabezados.items():
            self.tabla.heading(columna, text=titulo)
            self.tabla.column(
                columna,
                width=anchos[columna],
                minwidth=40,
                anchor="w" if columna in ("asignatura", "docente", "curso") else "center",
                stretch=columna in ("asignatura", "docente")
            )

        barra = ttk.Scrollbar(
            contenedorTabla,
            orient="vertical",
            command=self.tabla.yview
        )

        self.tabla.configure(yscrollcommand=barra.set)

        barra.pack(side="right", fill="y")
        self.tabla.pack(side="left", fill="both", expand=True)

    # ------------------------------------------------------------------
    # Carga de datos
    # ------------------------------------------------------------------

    @staticmethod
    def cursoDe(h):

        return h.get("curso") or (
            f"{h.get('carrera', '')} "
            f"{h.get('semestre', h.get('nivel', ''))} "
            f"{h.get('paralelo', '')}"
        ).strip()

    def obtenerBloques(self, nombreHorario=None):
        """Devuelve [(dia, bloque)] del horario indicado (o del seleccionado)."""

        if self.coordinador is None:
            return []

        nombre = nombreHorario or self.horarioSeleccionado

        return [
            (dia, h)
            for dia, lista in self.coordinador.gestor.horarios.items()
            for h in lista
            if self.coordinador.nombreHorarioDe(h) == nombre
        ]

    def ordenar(self, dia, h):

        return (
            self.cursoDe(h),
            GestorHorario.DIAS.index(dia) if dia in GestorHorario.DIAS else 99,
            h.get("horaInicio", "")
        )

    def mostrarEstado(self, mensaje, error=False):

        self.etiquetaEstado.config(
            text=mensaje,
            fg="#B91C1C" if error else self.verdeClaro
        )

    def cargarHorarios(self, seleccionar=None):

        nombres = (
            self.coordinador.obtenerNombresHorarios()
            if self.coordinador is not None else []
        )

        if not nombres:
            self.horarioSeleccionado = None
            self.cursoSeleccionado = None
            self.selectorHorario.set("")
            self.selectorCurso.set("")
            self.selectorHorario.config(state="disabled")
            self.selectorCurso.config(state="disabled")
            self.tabla.delete(*self.tabla.get_children())
            self.mostrarEstado(
                "No hay horarios registrados para modificar. Genera uno primero.",
                error=True
            )
            return

        self.selectorHorario["values"] = nombres

        self.horarioSeleccionado = (
            seleccionar if seleccionar in nombres else nombres[0]
        )

        self.selectorHorario.set(self.horarioSeleccionado)
        self.cargarCursos()

    def cargarCursos(self):

        cursos = sorted({self.cursoDe(h) for _, h in self.obtenerBloques()})

        self.selectorCurso["values"] = [self.TODOS] + cursos

        if self.cursoSeleccionado not in cursos and self.cursoSeleccionado != self.TODOS:
            self.cursoSeleccionado = cursos[0] if cursos else self.TODOS

        self.selectorCurso.set(self.cursoSeleccionado)
        self.dibujarTabla()

    def cambiarHorario(self, evento=None):

        self.horarioSeleccionado = self.selectorHorario.get()
        self.cursoSeleccionado = None
        self.mostrarEstado("")
        self.cargarCursos()

    def cambiarCurso(self, evento=None):

        self.cursoSeleccionado = self.selectorCurso.get()
        self.mostrarEstado("")
        self.dibujarTabla()

    def dibujarTabla(self, idSeleccion=None):

        self.tabla.delete(*self.tabla.get_children())

        todos = self.cursoSeleccionado == self.TODOS

        columnas = [c for c in self.encabezados if todos or c != "curso"]
        self.tabla.configure(displaycolumns=columnas)

        bloques = [
            (dia, h) for dia, h in self.obtenerBloques()
            if todos or self.cursoDe(h) == self.cursoSeleccionado
        ]

        bloques.sort(key=lambda b: self.ordenar(b[0], b[1]))

        for dia, h in bloques:

            libre = h.get("estado") == "libre" or not h.get("asignatura")

            self.tabla.insert(
                "",
                "end",
                iid=str(h["id"]),
                values=(
                    h["id"],
                    self.cursoDe(h),
                    dia,
                    "—" if libre else f"{h.get('horaInicio', '')}-{h.get('horaFin', '')}",
                    "(Sin clases)" if libre else h.get("asignatura", ""),
                    h.get("docente", "") or "—",
                    h.get("aula", "") or "—",
                    "Libre" if libre else str(h.get("estado", "")).capitalize()
                )
            )

        if idSeleccion is not None and self.tabla.exists(str(idSeleccion)):
            self.tabla.selection_set(str(idSeleccion))
            self.tabla.see(str(idSeleccion))

    def recargar(self, idSeleccion=None):

        gestor = self.coordinador.gestor
        gestor.cargarHorarios()

        # Garantiza que todo día sin clases tenga su bloque 'libre' con ID
        self.coordinador._asegurarBloquesLibresConId(
            nombre_horario_filtro=self.horarioSeleccionado
        )

        self.cargarCursos()

        if idSeleccion is not None:
            self.dibujarTabla(idSeleccion)

    # ------------------------------------------------------------------
    # Utilidades para los formularios
    # ------------------------------------------------------------------

    def obtenerHorarioSeleccionado(self):

        if self.coordinador is None:
            messagebox.showwarning(
                "Sesión requerida",
                "Debes iniciar sesión como coordinador para modificar horarios."
            )
            return None

        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Selecciona un bloque",
                "Primero selecciona un bloque en la tabla."
            )
            return None

        horario = Horario.buscar(self.coordinador.nombreUsuario, seleccion[0])

        if horario is None:
            messagebox.showerror(
                "No encontrado",
                "No se encontró el bloque seleccionado."
            )
            self.recargar()

        return horario

    def abrirFormulario(self, titulo, descripcion, ancho, alto):

        ventana = FormularioBase(
            self.contenedor,
            titulo,
            descripcion=descripcion,
            ancho=ancho,
            alto=alto
        )

        ventana.mostrar()

        try:
            ventana.grab_set()
        except tk.TclError:
            pass

        return ventana

    def crearCombo(self, contenedor, titulo, valores):

        tk.Label(
            contenedor,
            text=titulo,
            font=("Segoe UI", 11, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(anchor="w", pady=(0, 5))

        combo = ttk.Combobox(
            contenedor,
            values=valores,
            state="readonly",
            font=("Segoe UI", 11)
        )

        combo.pack(fill="x", ipady=4, pady=(0, 12))
        combo.bind("<MouseWheel>", lambda evento: "break")

        return combo

    @staticmethod
    def describirBloque(horario):

        if horario.esLibre:
            return f"Bloque {horario.id}: {horario.dia} (sin clases) · {horario.nombreCurso}"

        return (
            f"Bloque {horario.id}: {horario.nombreAsignatura} · {horario.dia} "
            f"{horario.horaInicio}-{horario.horaFin} · {horario.nombreCurso}"
        )

    def finalizar(self, ventana, horario, exito, mensaje):

        if not exito:
            messagebox.showerror("No se pudo modificar", mensaje, parent=ventana)
            return

        ventana.destroy()

        Eventos.notificar(
            "Modificación de horario",
            f"Bloque {horario.id} de '{self.horarioSeleccionado}': {mensaje}"
        )

        self.recargar(horario.id)
        self.mostrarEstado(mensaje)

    # ------------------------------------------------------------------
    # 1. Editar nombre del horario
    # ------------------------------------------------------------------

    def renombrarHorario(self):

        if self.coordinador is None or not self.horarioSeleccionado:
            messagebox.showwarning(
                "Sin horario",
                "No hay un horario seleccionado para renombrar."
            )
            return

        actual = self.horarioSeleccionado

        ventana = self.abrirFormulario(
            "Renombrar horario",
            f"Nuevo nombre para '{actual}'. Se aplicará a todos los bloques de este horario.",
            460,
            290
        )

        entrada = ventana.crearCampo(ventana.formulario, "Nuevo nombre")
        entrada.insert(0, actual)
        entrada.select_range(0, "end")

        def guardar():

            nuevoNombre = entrada.get().strip()

            exito, mensaje = self.coordinador.renombrarHorario(actual, nuevoNombre)

            if not exito:
                messagebox.showerror("No se pudo renombrar", mensaje, parent=ventana)
                return

            ventana.destroy()

            Eventos.notificar("Modificación de horario", mensaje)

            self.cargarHorarios(seleccionar=nuevoNombre)
            self.mostrarEstado(mensaje)

        ventana.crearBotones("Guardar", guardar)
        ventana.mostrar(entrada)

    # ------------------------------------------------------------------
    # 2. Asignatura (cambiar la asignatura de un bloque)
    # ------------------------------------------------------------------

    def docentesDe(self, asignatura):

        docentes = list(asignatura.docentes)

        if not docentes:
            docentes = [
                d for d in GestorAcademico.docentes.values()
                if any(a.lower() == asignatura.nombre.lower() for a in d.asignaturas)
            ]

        if not docentes:
            docentes = list(GestorAcademico.docentes.values())

        return docentes

    def cambiarAsignatura(self):

        horario = self.obtenerHorarioSeleccionado()

        if horario is None:
            return

        asignaturas = list(GestorAcademico.asignaturas.values())

        if not asignaturas:
            messagebox.showwarning(
                "Sin asignaturas",
                "No hay asignaturas registradas en el sistema."
            )
            return

        esLibre = horario.esLibre

        ventana = self.abrirFormulario(
            "Cambiar asignatura",
            self.describirBloque(horario)
            + ("\nEste día estaba libre: elige también la jornada y el aula." if esLibre else ""),
            520,
            610 if esLibre else 400
        )

        comboAsignatura = self.crearCombo(
            ventana.formulario,
            "Nueva asignatura",
            [
                f"{a.nombre} ({'Práctica' if a.requierePractica else 'Teórica'})"
                for a in asignaturas
            ]
        )

        comboDocente = self.crearCombo(ventana.formulario, "Docente", [])

        comboJornada = None
        comboAula = None

        if esLibre:
            comboJornada = self.crearCombo(ventana.formulario, "Jornada académica", [])
            comboAula = self.crearCombo(ventana.formulario, "Aula", [])

        opciones = {"docentes": [], "jornadas": [], "aulas": []}

        def alElegirAsignatura(evento=None):

            indice = comboAsignatura.current()

            if indice < 0:
                return

            asignatura = asignaturas[indice]

            opciones["docentes"] = self.docentesDe(asignatura)
            comboDocente["values"] = [d.nombre for d in opciones["docentes"]]
            comboDocente.set(opciones["docentes"][0].nombre if opciones["docentes"] else "")

            if not esLibre:
                return

            opciones["jornadas"] = (
                list(asignatura.jornadas)
                if asignatura.jornadas else list(GestorAcademico.jornadas)
            )

            comboJornada["values"] = [str(j) for j in opciones["jornadas"]]
            comboJornada.set(str(opciones["jornadas"][0]) if opciones["jornadas"] else "")

            aulas = (
                GestorAula.obtenerPracticas()
                if asignatura.requierePractica else GestorAula.obtenerTodas()
            )

            if horario.curso:
                aulas = [
                    a for a in aulas
                    if a.verificarCapacidad(horario.curso.cantidadEstudiantes)
                ]

            opciones["aulas"] = aulas
            comboAula["values"] = [a.descripcion() for a in aulas]
            comboAula.set(aulas[0].descripcion() if aulas else "")

        comboAsignatura.bind("<<ComboboxSelected>>", alElegirAsignatura)

        def guardar():

            indice = comboAsignatura.current()

            if indice < 0:
                messagebox.showwarning(
                    "Asignatura requerida",
                    "Selecciona la nueva asignatura.",
                    parent=ventana
                )
                return

            docente = (
                opciones["docentes"][comboDocente.current()]
                if comboDocente.current() >= 0 else None
            )

            jornada = None
            aula = None

            if esLibre:

                if comboJornada.current() >= 0:
                    jornada = opciones["jornadas"][comboJornada.current()]

                if comboAula.current() >= 0:
                    aula = opciones["aulas"][comboAula.current()]

                elif not opciones["aulas"]:
                    messagebox.showwarning(
                        "Sin aulas",
                        "No hay aulas disponibles con capacidad para este curso.",
                        parent=ventana
                    )
                    return

            exito, mensaje = horario.cambiarAsignatura(
                asignaturas[indice], docente, jornada, aula
            )

            self.finalizar(ventana, horario, exito, mensaje)

        ventana.crearBotones("Guardar", guardar)
        ventana.mostrar()

    # ------------------------------------------------------------------
    # 3. Aula
    # ------------------------------------------------------------------

    def cambiarAula(self):

        horario = self.obtenerHorarioSeleccionado()

        if horario is None:
            return

        if horario.esLibre:
            messagebox.showinfo(
                "Día sin clases",
                "Este día no tiene clases. Usa 'Cambiar asignatura' para asignar una."
            )
            return

        aulas = GestorAula.obtenerTodas()

        if not aulas:
            messagebox.showwarning(
                "Sin aulas",
                "No hay aulas registradas en el sistema."
            )
            return

        ventana = self.abrirFormulario(
            "Cambiar aula",
            self.describirBloque(horario),
            520,
            300
        )

        comboAula = self.crearCombo(
            ventana.formulario,
            "Nueva aula",
            [a.descripcion() for a in aulas]
        )

        actuales = [i for i, a in enumerate(aulas) if a.nombre == horario.nombreAula]

        if actuales:
            comboAula.current(actuales[0])

        def guardar():

            indice = comboAula.current()

            if indice < 0:
                messagebox.showwarning(
                    "Aula requerida",
                    "Selecciona la nueva aula.",
                    parent=ventana
                )
                return

            exito, mensaje = horario.cambiarAula(aulas[indice])
            self.finalizar(ventana, horario, exito, mensaje)

        ventana.crearBotones("Guardar", guardar)
        ventana.mostrar()

    # ------------------------------------------------------------------
    # 4. Día
    # ------------------------------------------------------------------

    def cambiarDia(self):

        horario = self.obtenerHorarioSeleccionado()

        if horario is None:
            return

        if horario.esLibre:
            messagebox.showinfo(
                "Día sin clases",
                "Este día no tiene clases. Usa 'Reordenar' para mover una clase a este día."
            )
            return

        dias = [d for d in GestorHorario.DIAS if d != horario.dia]

        ventana = self.abrirFormulario(
            "Cambiar día",
            self.describirBloque(horario),
            520,
            280
        )

        comboDia = self.crearCombo(ventana.formulario, "Nuevo día", dias)
        comboDia.current(0)

        def guardar():

            if comboDia.current() < 0:
                messagebox.showwarning(
                    "Día requerido",
                    "Selecciona el nuevo día.",
                    parent=ventana
                )
                return

            exito, mensaje = horario.cambiarDia(comboDia.get())
            self.finalizar(ventana, horario, exito, mensaje)

        ventana.crearBotones("Guardar", guardar)
        ventana.mostrar()

    # ------------------------------------------------------------------
    # 2b. Reordenar (intercambiar asignatura y horas con otro bloque)
    # ------------------------------------------------------------------

    def reordenar(self):

        horario = self.obtenerHorarioSeleccionado()

        if horario is None:
            return

        otros = [
            (dia, h) for dia, h in self.obtenerBloques()
            if str(h["id"]) != horario.id
        ]

        if not otros:
            messagebox.showinfo(
                "Sin bloques",
                "No hay otros bloques de horario disponibles para reordenar."
            )
            return

        otros.sort(key=lambda b: self.ordenar(b[0], b[1]))

        def texto(dia, h):

            if h.get("estado") == "libre" or not h.get("asignatura"):
                detalle = "(Sin clases)"
            else:
                detalle = (
                    f"{h.get('horaInicio', '')}-{h.get('horaFin', '')} "
                    f"{h.get('asignatura', '')}"
                )

            return f"ID {h['id']} | {self.cursoDe(h)} | {dia} | {detalle}"

        ventana = self.abrirFormulario(
            "Reordenar bloques",
            self.describirBloque(horario)
            + "\nSe intercambiarán el día y la hora con el bloque que elijas.",
            600,
            320
        )

        comboOtro = self.crearCombo(
            ventana.formulario,
            "Intercambiar con",
            [texto(dia, h) for dia, h in otros]
        )

        def guardar():

            indice = comboOtro.current()

            if indice < 0:
                messagebox.showwarning(
                    "Bloque requerido",
                    "Selecciona el bloque con el que quieres reordenar.",
                    parent=ventana
                )
                return

            otro = Horario.buscar(
                self.coordinador.nombreUsuario,
                otros[indice][1]["id"]
            )

            if otro is None:
                messagebox.showerror(
                    "No encontrado",
                    "No se encontró el bloque seleccionado.",
                    parent=ventana
                )
                return

            exito, mensaje = horario.reordenarCon(otro)
            self.finalizar(ventana, horario, exito, mensaje)

        ventana.crearBotones("Reordenar", guardar)
        ventana.mostrar()
