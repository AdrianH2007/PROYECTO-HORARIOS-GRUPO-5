import tkinter as tk
from tkinter import ttk, messagebox

from Clases.Eventos import Eventos
from Persistencia import GestorAcademico, GestorAula
from .Componentes import BotonRedondeado


class InterfazGenerarHorarios:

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
        self.asignaturasPeriodo = []
        self.marcadas = set()

        GestorAcademico.asegurarCargado()

        self.crearInterfaz()
        self.cargarPeriodos()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------

    def crearInterfaz(self):

        tk.Label(
            self.contenedor,
            text="Generar horarios",
            font=("Segoe UI", 22, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenedor,
            text="Elige el período y las asignaturas con las que se generará el horario.",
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

        self.crearSelectorPeriodo()
        self.crearBarraAcciones()
        self.crearTabla()
        self.crearResultado()

    def crearSelectorPeriodo(self):

        barra = tk.Frame(self.panel, bg=self.blanco)
        barra.pack(fill="x", padx=15, pady=(15, 10))

        tk.Label(
            barra,
            text="Período académico:",
            font=("Segoe UI", 11, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(side="left", padx=(0, 12))

        self.selectorPeriodo = ttk.Combobox(
            barra,
            state="readonly",
            font=("Segoe UI", 11),
            width=18
        )

        self.selectorPeriodo.pack(side="left", ipady=5)

        self.selectorPeriodo.bind("<MouseWheel>", lambda evento: "break")
        self.selectorPeriodo.bind("<<ComboboxSelected>>", self.cambiarPeriodo)

    def crearBarraAcciones(self):

        barra = tk.Frame(self.panel, bg=self.blanco)
        barra.pack(fill="x", padx=15, pady=(0, 10))

        self.etiquetaConteo = tk.Label(
            barra,
            text="",
            font=("Segoe UI", 10),
            bg=self.blanco,
            fg=self.textoSecundario
        )

        self.etiquetaConteo.pack(side="left")

        self.botonGenerar = BotonRedondeado(
            barra,
            texto="Generar horario",
            comando=self.generar,
            colorFondo=self.verdeClaro,
            colorHover=self.verdeOscuro,
            colorTexto=self.blanco,
            radio=20,
            alto=38,
            alineacion="center"
        )

        self.botonGenerar.configure(width=170)
        self.botonGenerar.pack(side="right")

        botonTodas = BotonRedondeado(
            barra,
            texto="Marcar / desmarcar todas",
            comando=self.alternarTodas,
            colorFondo=self.verdeSuave,
            colorHover=self.borde,
            colorTexto=self.texto,
            radio=20,
            alto=38,
            alineacion="center"
        )

        botonTodas.configure(width=210)
        botonTodas.pack(side="right", padx=(0, 10))

    def crearTabla(self):

        contenedorTabla = tk.Frame(self.panel, bg=self.blanco)
        contenedorTabla.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        estilo = ttk.Style(contenedorTabla)

        estilo.configure(
            "Generar.Treeview",
            background=self.blanco,
            foreground=self.texto,
            fieldbackground=self.blanco,
            rowheight=30,
            font=("Segoe UI", 10)
        )

        estilo.configure(
            "Generar.Treeview.Heading",
            background=self.verdeSuave,
            foreground=self.texto,
            font=("Segoe UI", 10, "bold")
        )

        encabezados = {
            "marca": "",
            "asignatura": "Asignatura",
            "tipo": "Tipo",
            "docentes": "Docente(s)",
            "cursos": "Cursos",
            "estado": "Estado"
        }

        self.tabla = ttk.Treeview(
            contenedorTabla,
            columns=tuple(encabezados.keys()),
            show="headings",
            selectmode="none",
            style="Generar.Treeview"
        )

        anchos = {
            "marca": 45,
            "asignatura": 230,
            "tipo": 80,
            "docentes": 200,
            "cursos": 70,
            "estado": 110
        }

        for columna, titulo in encabezados.items():
            self.tabla.heading(columna, text=titulo)
            self.tabla.column(
                columna,
                width=anchos[columna],
                minwidth=40,
                anchor="w" if columna in ("asignatura", "docentes") else "center",
                stretch=columna in ("asignatura", "docentes")
            )

        barra = ttk.Scrollbar(
            contenedorTabla,
            orient="vertical",
            command=self.tabla.yview
        )

        self.tabla.configure(yscrollcommand=barra.set)

        barra.pack(side="right", fill="y")
        self.tabla.pack(side="left", fill="both", expand=True)

        self.tabla.bind("<Button-1>", self.alternarFila)

    def crearResultado(self):

        # Se muestra solo después de generar
        self.panelResultado = tk.Frame(
            self.panel,
            bg=self.verdeSuave
        )

        self.etiquetaResultado = tk.Label(
            self.panelResultado,
            text="",
            font=("Segoe UI", 11, "bold"),
            bg=self.verdeSuave,
            fg=self.texto,
            anchor="w",
            justify="left"
        )

        self.etiquetaResultado.pack(fill="x", padx=15, pady=(10, 0))

        self.textoAdvertencias = tk.Text(
            self.panelResultado,
            height=4,
            font=("Segoe UI", 10),
            bg=self.verdeSuave,
            fg=self.textoSecundario,
            relief="flat",
            wrap="word",
            state="disabled"
        )

        self.textoAdvertencias.pack(fill="x", padx=15, pady=(0, 10))

    # ------------------------------------------------------------------
    # Carga de datos
    # ------------------------------------------------------------------

    def cargarPeriodos(self):

        periodos = sorted(GestorAcademico.periodos.keys(), reverse=True)

        if not periodos:
            self.periodoSeleccionado = None
            self.selectorPeriodo.set("Sin períodos")
            self.selectorPeriodo.config(state="disabled")
            self.cargarAsignaturas()
            return

        self.selectorPeriodo["values"] = periodos
        self.selectorPeriodo.set(periodos[0])
        self.periodoSeleccionado = periodos[0]
        self.cargarAsignaturas()

    def cambiarPeriodo(self, evento=None):

        self.periodoSeleccionado = self.selectorPeriodo.get()
        self.ocultarResultado()
        self.cargarAsignaturas()

    def obtenerCursos(self, asignatura):

        cursos = list(asignatura.cursos)

        if not cursos:
            cursos = [
                curso for curso in GestorAcademico.cursos.values()
                if any(
                    a.nombre.lower() == asignatura.nombre.lower()
                    for a in curso.asignaturas
                )
            ]

        return cursos

    def cargarAsignaturas(self):

        self.tabla.delete(*self.tabla.get_children())
        self.marcadas.clear()
        self.asignaturasPeriodo = []

        periodo = GestorAcademico.periodos.get(self.periodoSeleccionado)

        if periodo is not None:
            self.asignaturasPeriodo = list(periodo.asignaturas)

        for indice, asignatura in enumerate(self.asignaturasPeriodo):

            docentes = ", ".join(d.nombre for d in asignatura.docentes)
            cantidadCursos = len(self.obtenerCursos(asignatura))

            if cantidadCursos == 0:
                estado = "Sin cursos"
            elif not asignatura.docentes:
                estado = "Sin docente"
            else:
                estado = "Lista"

            fila = str(indice)

            self.tabla.insert(
                "",
                "end",
                iid=fila,
                values=(
                    "☑",
                    asignatura.nombre,
                    "Práctica" if asignatura.requierePractica else "Teórica",
                    docentes or "—",
                    cantidadCursos,
                    estado
                )
            )

            self.marcadas.add(fila)

        self.actualizarConteo()

    # ------------------------------------------------------------------
    # Selección de asignaturas
    # ------------------------------------------------------------------

    def alternarFila(self, evento):

        if self.tabla.identify_region(evento.x, evento.y) != "cell":
            return

        fila = self.tabla.identify_row(evento.y)

        if not fila:
            return

        if fila in self.marcadas:
            self.marcadas.remove(fila)
        else:
            self.marcadas.add(fila)

        self.tabla.set(fila, "marca", "☑" if fila in self.marcadas else "☐")
        self.actualizarConteo()

    def alternarTodas(self):

        filas = self.tabla.get_children()

        if not filas:
            return

        marcarTodas = len(self.marcadas) < len(filas)

        self.marcadas.clear()

        for fila in filas:
            if marcarTodas:
                self.marcadas.add(fila)
            self.tabla.set(fila, "marca", "☑" if marcarTodas else "☐")

        self.actualizarConteo()

    def actualizarConteo(self):

        total = len(self.asignaturasPeriodo)

        if total == 0:
            self.etiquetaConteo.config(
                text="Este período no tiene asignaturas registradas."
            )
        else:
            self.etiquetaConteo.config(
                text=f"{len(self.marcadas)} de {total} asignaturas seleccionadas"
            )

    # ------------------------------------------------------------------
    # Generación
    # ------------------------------------------------------------------

    def periodoTieneHorarios(self, nombrePeriodo):

        return any(
            bloque.get("periodo", "") == nombrePeriodo
            for bloques in self.coordinador.gestor.horarios.values()
            for bloque in bloques
        )

    def generar(self):

        if self.coordinador is None:
            messagebox.showwarning(
                "Sesión requerida",
                "Debes iniciar sesión como coordinador para generar horarios."
            )
            return

        if not self.periodoSeleccionado:
            messagebox.showwarning(
                "Período requerido",
                "No hay períodos académicos registrados. Registra uno en Datos académicos."
            )
            return

        if not self.asignaturasPeriodo:
            messagebox.showwarning(
                "Sin asignaturas",
                f"El período {self.periodoSeleccionado} no tiene asignaturas registradas."
            )
            return

        if not self.marcadas:
            messagebox.showwarning(
                "Sin selección",
                "Marca al menos una asignatura para generar el horario."
            )
            return

        if not GestorAula.obtenerTodas():
            messagebox.showwarning(
                "Sin aulas",
                "No hay aulas registradas en el sistema."
            )
            return

        if not GestorAcademico.jornadas:
            messagebox.showwarning(
                "Sin jornadas",
                "No hay jornadas académicas registradas en el sistema."
            )
            return

        if self.periodoTieneHorarios(self.periodoSeleccionado):
            confirmar = messagebox.askyesno(
                "Reemplazar horarios",
                f"El período {self.periodoSeleccionado} ya tiene horarios generados.\n\n"
                "Al generar de nuevo se reemplazará todo el horario de este período. "
                "¿Deseas continuar?"
            )

            if not confirmar:
                return

        asignaturas = [
            self.asignaturasPeriodo[int(fila)]
            for fila in sorted(self.marcadas, key=int)
        ]

        exito = self.coordinador.generarHorarios(
            nombre_periodo=self.periodoSeleccionado,
            asignaturas_seleccionadas=asignaturas,
            mostrarEnConsola=False
        )

        advertencias = getattr(self.coordinador, "ultimasAdvertencias", [])

        if exito:
            bloques = getattr(self.coordinador, "ultimosBloques", 0)

            Eventos.notificar(
                "Generación de horarios",
                f"Período {self.periodoSeleccionado}: {bloques} bloques con clase"
            )

            self.mostrarResultado(
                f"Horario generado: {bloques} bloques de clase para el período "
                f"{self.periodoSeleccionado}.",
                advertencias
            )
        else:
            self.mostrarResultado(
                "No se pudo generar ningún horario.",
                advertencias
            )

    def mostrarResultado(self, resumen, advertencias):

        self.etiquetaResultado.config(text=resumen)

        self.textoAdvertencias.config(state="normal")
        self.textoAdvertencias.delete("1.0", "end")

        if advertencias:
            self.textoAdvertencias.insert(
                "end",
                "Advertencias:\n" + "\n".join(f"• {adv}" for adv in advertencias)
            )

        self.textoAdvertencias.config(state="disabled")

        self.panelResultado.pack(fill="x", padx=15, pady=(0, 15))

    def ocultarResultado(self):

        self.panelResultado.pack_forget()