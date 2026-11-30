import re
import tkinter as tk
from tkinter import ttk, messagebox

from Clases.Eventos import Eventos
from Persistencia import GestorAcademico, GestorAula, GestorHorario
from .Componentes import BotonRedondeado


class InterfazEliminarHorarios:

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
        self.cargarHorarios()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------

    def crearInterfaz(self):

        tk.Label(
            self.contenedor,
            text="Eliminar horarios",
            font=("Segoe UI", 22, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenedor,
            text="Selecciona uno o varios bloques para enviarlos a la papelera. "
                 "Podrás recuperarlos en Recuperar horarios.",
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
            barra, "Eliminar seleccionados", self.eliminarSeleccionados, 190,
            peligro=True
        ).pack(side="left", padx=(0, 8))

        self.crearBoton(
            barra, "Eliminar curso completo", self.eliminarCurso, 200
        ).pack(side="left", padx=(0, 8))

        self.crearBoton(
            barra, "Eliminar horario completo", self.eliminarHorarioCompleto, 215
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

    def crearBoton(self, contenedor, texto, comando, ancho, peligro=False):

        boton = BotonRedondeado(
            contenedor,
            texto=texto,
            comando=comando,
            colorFondo=self.rojo if peligro else self.verdeSuave,
            colorHover=self.rojoHover if peligro else self.borde,
            colorTexto=self.blanco if peligro else self.texto,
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
            "Eliminar.Treeview",
            background=self.blanco,
            foreground=self.texto,
            fieldbackground=self.blanco,
            rowheight=30,
            font=("Segoe UI", 10)
        )

        estilo.configure(
            "Eliminar.Treeview.Heading",
            background=self.verdeSuave,
            foreground=self.texto,
            font=("Segoe UI", 10, "bold")
        )

        estilo.map(
            "Eliminar.Treeview",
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
            style="Eliminar.Treeview"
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

    @staticmethod
    def esClase(h):

        return h.get("estado") != "libre" and bool(h.get("asignatura"))

    def obtenerBloques(self, nombreHorario=None):
        """Devuelve [(dia, bloque)] con clases del horario indicado (o del seleccionado)."""

        if self.coordinador is None:
            return []

        nombre = nombreHorario or self.horarioSeleccionado

        return [
            (dia, h)
            for dia, lista in self.coordinador.gestor.horarios.items()
            for h in lista
            if self.coordinador.nombreHorarioDe(h) == nombre
            and self.esClase(h)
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
            fg=self.rojo if error else self.verdeClaro
        )

    def nombresConClases(self):

        if self.coordinador is None:
            return []

        nombres = []

        for lista in self.coordinador.gestor.horarios.values():
            for h in lista:
                if not self.esClase(h):
                    continue
                nom = self.coordinador.nombreHorarioDe(h)
                if nom not in nombres:
                    nombres.append(nom)

        return nombres

    def cargarHorarios(self, seleccionar=None):

        nombres = self.nombresConClases()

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
            self.mostrarEstado(
                "No hay horarios con clases para eliminar.",
                error=True
            )
            return

        self.selectorHorario.config(state="readonly")
        self.selectorCurso.config(state="readonly")
        self.nombresPorEtiqueta = {self.etiquetaDe(n): n for n in nombres}
        self.selectorHorario["values"] = list(self.nombresPorEtiqueta.keys())

        self.horarioSeleccionado = (
            seleccionar if seleccionar in nombres else nombres[0]
        )

        self.selectorHorario.set(self.etiquetaDe(self.horarioSeleccionado))
        self.cargarCursos()

    def cargarCursos(self):

        cursos = sorted({self.cursoDe(h) for _, h in self.obtenerBloques()})

        self.selectorCurso["values"] = [self.TODOS] + cursos

        if self.cursoSeleccionado not in cursos and self.cursoSeleccionado != self.TODOS:
            self.cursoSeleccionado = cursos[0] if cursos else self.TODOS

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
            (dia, h) for dia, h in self.obtenerBloques()
            if todos or self.cursoDe(h) == self.cursoSeleccionado
        ]

        bloques.sort(key=lambda b: self.ordenar(b[0], b[1]))

        return bloques

    def dibujarTabla(self):

        self.tabla.delete(*self.tabla.get_children())

        todos = self.cursoSeleccionado == self.TODOS

        columnas = [c for c in self.encabezados if todos or c != "curso"]
        self.tabla.configure(displaycolumns=columnas)

        visibles = self.bloquesVisibles()
        cursos = {self.cursoDe(h) for _, h in visibles}

        self.etiquetaResumen.config(
            text=f"{len(visibles)} clases · {len(cursos)} curso(s)"
        )

        for dia, h in visibles:

            self.tabla.insert(
                "",
                "end",
                iid=str(h["id"]),
                values=(
                    h["id"],
                    self.cursoDe(h),
                    dia,
                    f"{h.get('horaInicio', '')}-{h.get('horaFin', '')}",
                    h.get("asignatura", ""),
                    h.get("docente", "") or "—",
                    h.get("aula", "") or "—"
                )
            )

    # ------------------------------------------------------------------
    # Eliminación
    # ------------------------------------------------------------------

    def sesionValida(self):

        if self.coordinador is None:
            messagebox.showwarning(
                "Sesión requerida",
                "Debes iniciar sesión como coordinador para eliminar horarios."
            )
            return False

        return True

    def eliminarBloques(self, ids, descripcion):
        """Envía a la papelera los bloques con esos ID. Devuelve cuántos se eliminaron."""

        eliminados = 0

        for idBloque in ids:
            if self.coordinador.eliminarHorario(idBloque):
                eliminados += 1

        if eliminados:
            Eventos.notificar(
                "Eliminación de horarios",
                f"{descripcion}: {eliminados} bloques enviados a la papelera"
            )

        self.coordinador.gestor.cargarHorarios()
        self.cargarHorarios(seleccionar=self.horarioSeleccionado)

        if eliminados:
            self.mostrarEstado(
                f"{eliminados} bloque(s) enviado(s) a la papelera. "
                "Puedes recuperarlos en Recuperar horarios."
            )
        else:
            self.mostrarEstado("No se pudo eliminar ningún bloque.", error=True)

        return eliminados

    def eliminarSeleccionados(self):

        if not self.sesionValida():
            return

        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Sin selección",
                "Selecciona al menos un bloque de la tabla."
            )
            return

        confirmar = messagebox.askyesno(
            "Eliminar bloques",
            f"¿Enviar {len(seleccion)} bloque(s) a la papelera?\n\n"
            "Podrás recuperarlos más adelante."
        )

        if not confirmar:
            return

        self.eliminarBloques(
            list(seleccion),
            f"Horario {self.horarioSeleccionado}"
        )

    def eliminarCurso(self):

        if not self.sesionValida():
            return

        if not self.horarioSeleccionado:
            return

        if self.cursoSeleccionado in (None, self.TODOS):
            messagebox.showwarning(
                "Curso requerido",
                "Elige un curso específico en el selector para eliminarlo completo."
            )
            return

        ids = [str(h["id"]) for _, h in self.bloquesVisibles()]

        if not ids:
            return

        confirmar = messagebox.askyesno(
            "Eliminar curso",
            f"¿Enviar a la papelera las {len(ids)} clases de "
            f"{self.cursoSeleccionado}?\n\nPodrás recuperarlas más adelante."
        )

        if not confirmar:
            return

        self.eliminarBloques(
            ids,
            f"Curso {self.cursoSeleccionado} ({self.horarioSeleccionado})"
        )

    def eliminarHorarioCompleto(self):

        if not self.sesionValida():
            return

        if not self.horarioSeleccionado:
            return

        ids = [str(h["id"]) for _, h in self.obtenerBloques()]

        if not ids:
            return

        confirmar = messagebox.askyesno(
            "Eliminar horario completo",
            f"¿Enviar a la papelera todo el horario "
            f"'{self.etiquetaDe(self.horarioSeleccionado)}' ({len(ids)} bloques)?\n\n"
            "Podrás recuperarlo más adelante."
        )

        if not confirmar:
            return

        self.eliminarBloques(ids, f"Horario {self.horarioSeleccionado}")