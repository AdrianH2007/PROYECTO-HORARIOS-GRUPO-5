import re
import tkinter as tk
from tkinter import ttk, messagebox

from Clases.Eventos import Eventos
from Persistencia import GestorAcademico, GestorAula, GestorHorario
from .Componentes import BotonRedondeado


class InterfazRecuperarHorarios:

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
        self.rojo = "#B91C1C"
        self.rojoHover = "#7F1D1D"

        self.horarioSeleccionado = None
        self.cursoSeleccionado = None
        self.nombresPorEtiqueta = {}

        GestorAcademico.asegurarCargado()
        GestorAula.obtenerTodas()

        if self.coordinador is not None:
            self.coordinador.gestor.cargarHorarios()

        self.crearInterfaz()

        if not self.cargarHorarios():
            self.mostrarEstado("La papelera está vacía.", error=True)

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------

    def crearInterfaz(self):

        tk.Label(
            self.contenedor,
            text="Recuperar horarios",
            font=("Segoe UI", 22, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenedor,
            text="Estos son los bloques en la papelera. Recupéralos al horario "
                 "o bórralos definitivamente.",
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

        self.etiquetaResumen = tk.Label(
            barra,
            text="",
            font=("Segoe UI", 10),
            bg=self.blanco,
            fg=self.textoSecundario
        )

        self.etiquetaResumen.pack(side="right")

    def crearAcciones(self):

        barra = tk.Frame(self.panel, bg=self.blanco)
        barra.pack(fill="x", padx=15, pady=(0, 5))

        self.crearBoton(
            barra, "Recuperar seleccionados", self.recuperarSeleccionados, 200,
            principal=True
        ).pack(side="left", padx=(0, 8))

        self.crearBoton(
            barra, "Recuperar todos los mostrados", self.recuperarMostrados, 250
        ).pack(side="left", padx=(0, 8))

        self.crearBoton(
            barra, "Borrar definitivamente", self.borrarSeleccionados, 200,
            peligro=True
        ).pack(side="left")

        self.etiquetaEstado = tk.Label(
            self.panel,
            text="",
            font=("Segoe UI", 10),
            bg=self.blanco,
            fg=self.verdeClaro,
            anchor="w",
            justify="left"
        )

        self.etiquetaEstado.pack(fill="x", padx=15, pady=(5, 5))

    def crearBoton(self, contenedor, texto, comando, ancho,
                   principal=False, peligro=False):

        if peligro:
            fondo, hover, colorTexto = self.rojo, self.rojoHover, self.blanco
        elif principal:
            fondo, hover, colorTexto = self.verdeClaro, self.verdeOscuro, self.blanco
        else:
            fondo, hover, colorTexto = self.verdeSuave, self.borde, self.texto

        boton = BotonRedondeado(
            contenedor,
            texto=texto,
            comando=comando,
            colorFondo=fondo,
            colorHover=hover,
            colorTexto=colorTexto,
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
            "Recuperar.Treeview",
            background=self.blanco,
            foreground=self.texto,
            fieldbackground=self.blanco,
            rowheight=30,
            font=("Segoe UI", 10)
        )

        estilo.configure(
            "Recuperar.Treeview.Heading",
            background=self.verdeSuave,
            foreground=self.texto,
            font=("Segoe UI", 10, "bold")
        )

        estilo.map(
            "Recuperar.Treeview",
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
            "aula": "Aula"
        }

        self.tabla = ttk.Treeview(
            contenedorTabla,
            columns=tuple(self.encabezados.keys()),
            show="headings",
            selectmode="extended",
            style="Recuperar.Treeview"
        )

        anchos = {
            "id": 45,
            "curso": 120,
            "dia": 85,
            "hora": 95,
            "asignatura": 200,
            "docente": 160,
            "aula": 60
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

        self.tabla.bind("<Control-a>", self.seleccionarTodo)
        self.tabla.bind("<Control-A>", self.seleccionarTodo)

    def seleccionarTodo(self, evento=None):

        self.tabla.selection_set(self.tabla.get_children())

        return "break"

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

    @staticmethod
    def etiquetaDe(nombre):
        """Unifica cómo se muestran los nombres: '2027-1' pasa a 'Horario 2027-1'."""

        nombre = str(nombre).strip()

        if re.fullmatch(r"\d{4}-\d+", nombre):
            return f"Horario {nombre}"

        return nombre

    def papelera(self):

        if self.coordinador is None:
            return []

        return self.coordinador.gestor.horariosEliminados

    def obtenerBloques(self, nombreHorario=None):
        """Devuelve los bloques de la papelera del horario indicado (o del seleccionado)."""

        nombre = nombreHorario or self.horarioSeleccionado

        return [
            h for h in self.papelera()
            if self.coordinador.nombreHorarioDe(h) == nombre
        ]

    def ordenar(self, h):

        dia = h.get("_dia_original", "")

        return (
            self.cursoDe(h),
            GestorHorario.DIAS.index(dia) if dia in GestorHorario.DIAS else 99,
            h.get("horaInicio", "")
        )

    def mostrarEstado(self, mensaje, error=False):

        self.etiquetaEstado.config(
            text=mensaje,
            fg=self.rojo if error else self.verdeClaro
        )

    def nombresConEliminados(self):

        nombres = []

        for h in self.papelera():
            nom = self.coordinador.nombreHorarioDe(h)
            if nom not in nombres:
                nombres.append(nom)

        return nombres

    def cargarHorarios(self, seleccionar=None):

        nombres = self.nombresConEliminados() if self.coordinador else []

        if not nombres:
            self.horarioSeleccionado = None
            self.cursoSeleccionado = None
            self.nombresPorEtiqueta = {}
            self.etiquetaResumen.config(text="")
            self.selectorHorario["values"] = []
            self.selectorCurso["values"] = []
            self.selectorHorario.set("")
            self.selectorCurso.set("")
            self.selectorHorario.config(state="disabled")
            self.selectorCurso.config(state="disabled")
            self.tabla.delete(*self.tabla.get_children())
            return False

        self.selectorHorario.config(state="readonly")
        self.selectorCurso.config(state="readonly")

        self.nombresPorEtiqueta = {self.etiquetaDe(n): n for n in nombres}
        self.selectorHorario["values"] = list(self.nombresPorEtiqueta.keys())

        self.horarioSeleccionado = (
            seleccionar if seleccionar in nombres else nombres[0]
        )

        self.selectorHorario.set(self.etiquetaDe(self.horarioSeleccionado))
        self.cargarCursos()

        return True

    def cargarCursos(self):

        cursos = sorted({self.cursoDe(h) for h in self.obtenerBloques()})

        self.selectorCurso["values"] = [self.TODOS] + cursos

        if self.cursoSeleccionado not in cursos and self.cursoSeleccionado != self.TODOS:
            self.cursoSeleccionado = self.TODOS

        self.selectorCurso.set(self.cursoSeleccionado)
        self.dibujarTabla()

    def cambiarHorario(self, evento=None):

        etiqueta = self.selectorHorario.get()
        self.horarioSeleccionado = self.nombresPorEtiqueta.get(etiqueta, etiqueta)
        self.cursoSeleccionado = None
        self.selectorHorario.selection_clear()
        self.mostrarEstado("")
        self.cargarCursos()

    def cambiarCurso(self, evento=None):

        self.cursoSeleccionado = self.selectorCurso.get()
        self.selectorCurso.selection_clear()
        self.mostrarEstado("")
        self.dibujarTabla()

    def bloquesVisibles(self):

        todos = self.cursoSeleccionado == self.TODOS

        bloques = [
            h for h in self.obtenerBloques()
            if todos or self.cursoDe(h) == self.cursoSeleccionado
        ]

        bloques.sort(key=self.ordenar)

        return bloques

    def dibujarTabla(self):

        self.tabla.delete(*self.tabla.get_children())

        todos = self.cursoSeleccionado == self.TODOS

        columnas = [c for c in self.encabezados if todos or c != "curso"]
        self.tabla.configure(displaycolumns=columnas)

        visibles = self.bloquesVisibles()
        cursos = {self.cursoDe(h) for h in visibles}

        self.etiquetaResumen.config(
            text=f"{len(visibles)} bloques en papelera · {len(cursos)} curso(s)"
        )

        for h in visibles:

            self.tabla.insert(
                "",
                "end",
                iid=str(h["id"]),
                values=(
                    h["id"],
                    self.cursoDe(h),
                    h.get("_dia_original", ""),
                    f"{h.get('horaInicio', '')}-{h.get('horaFin', '')}",
                    h.get("asignatura") or h.get("materia") or "—",
                    h.get("docente", "") or "—",
                    h.get("aula", "") or "—"
                )
            )

    def refrescar(self):

        self.coordinador.gestor.cargarHorarios()

        hayDatos = self.cargarHorarios(seleccionar=self.horarioSeleccionado)

        return hayDatos

    # ------------------------------------------------------------------
    # Recuperación y borrado
    # ------------------------------------------------------------------

    def sesionValida(self):

        if self.coordinador is None:
            messagebox.showwarning(
                "Sesión requerida",
                "Debes iniciar sesión como coordinador para recuperar horarios."
            )
            return False

        return True

    def recuperarBloques(self, ids):

        recuperados = 0
        fallidos = 0

        for idBloque in ids:
            if self.coordinador.recuperarHorario(idBloque):
                recuperados += 1
            else:
                fallidos += 1

        if recuperados:
            Eventos.notificar(
                "Recuperación de horarios",
                f"{self.etiquetaDe(self.horarioSeleccionado)}: "
                f"{recuperados} bloques recuperados"
            )

        hayDatos = self.refrescar()

        if recuperados and not fallidos:
            mensaje = f"{recuperados} bloque(s) recuperado(s) correctamente."
            error = False
        elif recuperados:
            mensaje = (
                f"{recuperados} bloque(s) recuperado(s). {fallidos} no se pudieron "
                "recuperar porque chocan con un horario actual (mismo día y hora "
                "con el aula, docente o curso)."
            )
            error = True
        else:
            mensaje = (
                "No se pudo recuperar: el bloque choca con un horario actual "
                "(mismo día y hora con el aula, docente o curso). "
                "Modifica o elimina el bloque que lo ocupa e inténtalo de nuevo."
            )
            error = True

        if not hayDatos and not error:
            mensaje += " La papelera quedó vacía."

        self.mostrarEstado(mensaje, error=error)

    def recuperarSeleccionados(self):

        if not self.sesionValida():
            return

        seleccion = list(self.tabla.selection())

        if not seleccion:
            messagebox.showwarning(
                "Sin selección",
                "Selecciona al menos un bloque de la tabla."
            )
            return

        self.recuperarBloques(seleccion)

    def recuperarMostrados(self):

        if not self.sesionValida():
            return

        ids = [str(h["id"]) for h in self.bloquesVisibles()]

        if not ids:
            return

        confirmar = messagebox.askyesno(
            "Recuperar bloques",
            f"¿Recuperar los {len(ids)} bloques mostrados en la tabla?"
        )

        if not confirmar:
            return

        self.recuperarBloques(ids)

    def borrarSeleccionados(self):

        if not self.sesionValida():
            return

        seleccion = list(self.tabla.selection())

        if not seleccion:
            messagebox.showwarning(
                "Sin selección",
                "Selecciona al menos un bloque de la tabla."
            )
            return

        confirmar = messagebox.askyesno(
            "Borrar definitivamente",
            f"¿Borrar {len(seleccion)} bloque(s) de la papelera?\n\n"
            "Esta acción no se puede deshacer.",
            icon="warning"
        )

        if not confirmar:
            return

        borrados = 0

        for idBloque in seleccion:
            if self.coordinador.borrarHorario(idBloque):
                borrados += 1

        if borrados:
            Eventos.notificar(
                "Borrado definitivo de horarios",
                f"{self.etiquetaDe(self.horarioSeleccionado)}: "
                f"{borrados} bloques borrados"
            )

        self.refrescar()

        if borrados:
            self.mostrarEstado(
                f"{borrados} bloque(s) borrado(s) definitivamente."
                + ("" if self.papelera() else " La papelera quedó vacía.")
            )
        else:
            self.mostrarEstado("No se pudo borrar ningún bloque.", error=True)