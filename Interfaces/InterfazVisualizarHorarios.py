import tkinter as tk
from tkinter import ttk


class InterfazVisualizarHorarios:

    DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes")

    PALETA = (
        "#DDF1EB", "#E3ECFA", "#FDF1D8", "#F6E1EA",
        "#E8E3F6", "#E0F0F5", "#F3E9DC", "#EAF3D6"
    )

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

        self.periodoSeleccionado = None
        self.cursoSeleccionado = None

        self.crearInterfaz()
        self.cargarPeriodos()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------

    def crearInterfaz(self):

        tk.Label(
            self.contenedor,
            text="Visualizar horarios",
            font=("Segoe UI", 22, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenedor,
            text="Consulta el horario semanal de cada curso por período.",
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
        self.crearAreaHorario()

    def crearFiltros(self):

        barra = tk.Frame(self.panel, bg=self.blanco)
        barra.pack(fill="x", padx=15, pady=(15, 10))

        tk.Label(
            barra,
            text="Período:",
            font=("Segoe UI", 11, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(side="left", padx=(0, 8))

        self.selectorPeriodo = ttk.Combobox(
            barra,
            state="readonly",
            font=("Segoe UI", 11),
            width=12
        )

        self.selectorPeriodo.pack(side="left", ipady=4)
        self.selectorPeriodo.bind("<MouseWheel>", lambda evento: "break")
        self.selectorPeriodo.bind("<<ComboboxSelected>>", self.cambiarPeriodo)

        tk.Label(
            barra,
            text="Curso:",
            font=("Segoe UI", 11, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(side="left", padx=(20, 8))

        self.selectorCurso = ttk.Combobox(
            barra,
            state="readonly",
            font=("Segoe UI", 11),
            width=22
        )

        self.selectorCurso.pack(side="left", ipady=4)
        self.selectorCurso.bind("<MouseWheel>", lambda evento: "break")
        self.selectorCurso.bind("<<ComboboxSelected>>", self.cambiarCurso)

        self.etiquetaResumen = tk.Label(
            barra,
            text="",
            font=("Segoe UI", 10),
            bg=self.blanco,
            fg=self.textoSecundario
        )

        self.etiquetaResumen.pack(side="right")

    def crearAreaHorario(self):

        zona = tk.Frame(self.panel, bg=self.blanco)
        zona.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.lienzo = tk.Canvas(
            zona,
            bg=self.blanco,
            highlightthickness=0,
            bd=0
        )

        barra = ttk.Scrollbar(
            zona,
            orient="vertical",
            command=self.lienzo.yview
        )

        self.lienzo.configure(yscrollcommand=barra.set)

        barra.pack(side="right", fill="y")
        self.lienzo.pack(side="left", fill="both", expand=True)

        self.cuadricula = tk.Frame(self.lienzo, bg=self.blanco)

        self.ventanaCuadricula = self.lienzo.create_window(
            (0, 0),
            window=self.cuadricula,
            anchor="nw"
        )

        self.cuadricula.bind(
            "<Configure>",
            lambda evento: self.lienzo.configure(
                scrollregion=self.lienzo.bbox("all")
            )
        )

        self.lienzo.bind(
            "<Configure>",
            lambda evento: self.lienzo.itemconfigure(
                self.ventanaCuadricula,
                width=evento.width
            )
        )

    # ------------------------------------------------------------------
    # Datos
    # ------------------------------------------------------------------

    def obtenerBloques(self):
        """Devuelve [(dia, bloque)] con los horarios guardados del coordinador."""

        if self.coordinador is None:
            return []

        return [
            (dia, bloque)
            for dia, bloques in self.coordinador.gestor.horarios.items()
            for bloque in bloques
        ]

    @staticmethod
    def periodoDe(bloque):

        return bloque.get("periodo") or "Sin período"

    @staticmethod
    def cursoDe(bloque):

        return bloque.get("curso") or (
            f"{bloque.get('carrera', '')} "
            f"{bloque.get('semestre', bloque.get('nivel', ''))} "
            f"{bloque.get('paralelo', '')}"
        ).strip()

    @staticmethod
    def esClase(bloque):

        return (
            bloque.get("estado") != "libre"
            and bool(bloque.get("asignatura"))
            and bool(bloque.get("horaInicio"))
        )

    def cargarPeriodos(self):

        periodos = sorted(
            {self.periodoDe(b) for _, b in self.obtenerBloques()},
            reverse=True
        )

        if not periodos:
            self.periodoSeleccionado = None
            self.cursoSeleccionado = None
            self.selectorPeriodo.set("")
            self.selectorCurso.set("")
            self.selectorPeriodo.config(state="disabled")
            self.selectorCurso.config(state="disabled")
            self.mostrarMensaje(
                "Aún no hay horarios generados. Usa la opción Generar horarios."
            )
            return

        self.selectorPeriodo["values"] = periodos
        self.selectorPeriodo.set(periodos[0])
        self.periodoSeleccionado = periodos[0]
        self.cargarCursos()

    def cargarCursos(self):

        cursos = sorted({
            self.cursoDe(b)
            for _, b in self.obtenerBloques()
            if self.periodoDe(b) == self.periodoSeleccionado
        })

        self.selectorCurso["values"] = cursos

        if cursos:
            self.selectorCurso.set(cursos[0])
            self.cursoSeleccionado = cursos[0]
        else:
            self.selectorCurso.set("")
            self.cursoSeleccionado = None

        self.dibujarHorario()

    def cambiarPeriodo(self, evento=None):

        self.periodoSeleccionado = self.selectorPeriodo.get()
        self.cargarCursos()

    def cambiarCurso(self, evento=None):

        self.cursoSeleccionado = self.selectorCurso.get()
        self.dibujarHorario()

    # ------------------------------------------------------------------
    # Dibujo del horario semanal
    # ------------------------------------------------------------------

    def limpiarCuadricula(self):

        for componente in self.cuadricula.winfo_children():
            componente.destroy()

        self.lienzo.yview_moveto(0)

    def mostrarMensaje(self, mensaje):

        self.limpiarCuadricula()
        self.etiquetaResumen.config(text="")

        tk.Label(
            self.cuadricula,
            text=mensaje,
            font=("Segoe UI", 11),
            bg=self.blanco,
            fg=self.textoSecundario
        ).pack(pady=40)

    def dibujarHorario(self):

        clases = [
            (dia, b)
            for dia, b in self.obtenerBloques()
            if self.periodoDe(b) == self.periodoSeleccionado
            and self.cursoDe(b) == self.cursoSeleccionado
            and self.esClase(b)
        ]

        if not clases:
            self.mostrarMensaje("Este curso no tiene clases en el horario.")
            return

        self.limpiarCuadricula()

        franjas = sorted({(b["horaInicio"], b.get("horaFin", "")) for _, b in clases})
        asignaturas = sorted({b["asignatura"] for _, b in clases})
        colores = {
            nombre: self.PALETA[i % len(self.PALETA)]
            for i, nombre in enumerate(asignaturas)
        }

        self.etiquetaResumen.config(
            text=f"{len(clases)} clases · {len(asignaturas)} asignaturas"
        )

        for columna in range(1, len(self.DIAS) + 1):
            self.cuadricula.grid_columnconfigure(columna, weight=1, uniform="dia")

        self.crearCelda(0, 0, "Hora", cabecera=True)

        for columna, dia in enumerate(self.DIAS, start=1):
            self.crearCelda(0, columna, dia, cabecera=True)

        for fila, (inicio, fin) in enumerate(franjas, start=1):

            self.crearCelda(fila, 0, f"{inicio}\n{fin}", hora=True)

            for columna, dia in enumerate(self.DIAS, start=1):

                bloque = next(
                    (
                        b for d, b in clases
                        if d == dia
                        and b["horaInicio"] == inicio
                        and b.get("horaFin", "") == fin
                    ),
                    None
                )

                if bloque is None:
                    self.crearCelda(fila, columna, "")
                else:
                    self.crearCeldaClase(fila, columna, bloque, colores)

    def crearCelda(self, fila, columna, texto, cabecera=False, hora=False):

        etiqueta = tk.Label(
            self.cuadricula,
            text=texto,
            font=("Segoe UI", 10, "bold") if (cabecera or hora) else ("Segoe UI", 9),
            bg=self.verdeClaro if cabecera else self.fondo,
            fg=self.blanco if cabecera else self.texto,
            width=9 if columna == 0 else 1,
            height=2 if cabecera else 4
        )

        etiqueta.grid(
            row=fila,
            column=columna,
            sticky="nsew",
            padx=1,
            pady=1
        )

    def crearCeldaClase(self, fila, columna, bloque, colores):

        color = colores[bloque["asignatura"]]

        marco = tk.Frame(
            self.cuadricula,
            bg=color,
            highlightbackground=self.borde,
            highlightthickness=1
        )

        marco.grid(row=fila, column=columna, sticky="nsew", padx=1, pady=1)

        nombre = bloque["asignatura"]

        if bloque.get("estado") == "editado":
            nombre += " ✎"

        tipo = " (Práctica)" if bloque.get("tipoAula") == "practica" else ""

        lineas = (
            (nombre, ("Segoe UI", 9, "bold")),
            (bloque.get("docente", ""), ("Segoe UI", 9)),
            (f"Aula {bloque.get('aula', '—') or '—'}{tipo}", ("Segoe UI", 9))
        )

        for texto, fuente in lineas:
            tk.Label(
                marco,
                text=texto,
                font=fuente,
                bg=color,
                fg=self.texto,
                wraplength=140,
                justify="left",
                anchor="w"
            ).pack(fill="x", padx=6, pady=(3, 0))