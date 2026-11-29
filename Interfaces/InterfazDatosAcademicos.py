
import tkinter as tk
import re
from datetime import datetime

from Clases.Eventos import Eventos
from .Componentes import BotonRedondeado, PanelRegistros, FormularioBase, TablaRegistros
from Clases.periodo import GestionPeriodo
from tkinter import ttk, messagebox
from Persistencia import GestorAcademico, GestorEstructuraAcademica, GestorHorario
from Clases.Cursos import Curso
from Clases.Docente import Docente


class InterfazDatosAcademicos:

    def __init__(self, contenedor, coordinador=None):

        self.contenedor = contenedor
        self.coordinador = coordinador
        self.gestionPeriodo = GestionPeriodo()

        self.verdeOscuro = "#123D40"
        self.verdeClaro = "#25877D"
        self.verdeSuave = "#DDF1EB"
        self.fondo = "#F4F8F7"
        self.blanco = "#FFFFFF"
        self.texto = "#123D40"
        self.textoSecundario = "#475569"
        self.borde = "#D4E4E0"

        self.botonesPestanas = {}
        self.pestanaActiva = None

        self.periodoSeleccionado = None
        self.carreraSeleccionada = None
        
        self.crearInterfaz()

    def crearInterfaz(self):

        tk.Label(
            self.contenedor,
            text="Gestión académica",
            font=("Segoe UI", 22, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenedor,
            text="Organiza la información necesaria para generar los horarios.",
            font=("Segoe UI", 11),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", pady=(5, 20))

        self.crearPestanas()

        self.panelPestana = tk.Frame(
            self.contenedor,
            bg=self.fondo
        )

        self.panelPestana.pack(
            fill="both",
            expand=True,
            pady=(20, 0)
        )

        self.seleccionarPestana("Períodos")

    def crearPestanas(self):

        barraPestanas = tk.Frame(
            self.contenedor,
            bg=self.blanco,
            highlightbackground=self.borde,
            highlightthickness=1
        )

        barraPestanas.pack(fill="x")

        pestanas = [
            "Períodos",
            "Carreras",
            "Cursos",
            "Asignaturas",
            "Docentes",
            "Aulas"
        ]

        for indice, nombre in enumerate(pestanas):

            barraPestanas.grid_columnconfigure(
                indice,
                weight=1,
                uniform="pestanas"
            )

            boton = BotonRedondeado(
                barraPestanas,
                texto=nombre,
                comando=lambda n=nombre: self.seleccionarPestana(n),
                colorFondo=self.blanco,
                colorTexto=self.texto,
                colorHover=self.verdeSuave,
                radio=20,
                alto=40,
                alineacion="center"
            )

            boton.configure(width=1)

            boton.grid(
                row=0,
                column=indice,
                sticky="ew",
                padx=4,
                pady=5
            )

            self.botonesPestanas[nombre] = boton

    def seleccionarPestana(self, nombre):

        self.pestanaActiva = nombre

        for texto, boton in self.botonesPestanas.items():
            boton.seleccionar(texto == nombre)

        for componente in self.panelPestana.winfo_children():
            componente.destroy()

        if nombre == "Períodos":
            self.mostrarPeriodos()

        elif nombre == "Carreras":
            self.mostrarCarreras()

        elif nombre == "Cursos":
            self.mostrarCursos()

        elif nombre == "Asignaturas":
            self.mostrarAsignaturas()

        elif nombre == "Docentes":
            self.mostrarDocentes()

        else:
            tk.Label(
                self.panelPestana,
                text=nombre,
                font=("Segoe UI", 18, "bold"),
                bg=self.fondo,
                fg=self.texto
            ).pack(anchor="w")

    def mostrarPeriodos(self):

        encabezados = {
            "nombre": "Nombre",
            "inicio": "Fecha de inicio",
            "fin": "Fecha de fin",
            "parciales": "Parciales"
        }

        self.panelPeriodos = PanelRegistros(
            self.panelPestana,
            tituloResumen="PERÍODOS ACADÉMICOS REGISTRADOS",
            tituloTabla="Períodos registrados",
            textoRegistrar="+ Registrar período",
            encabezados=encabezados,
            comandoRegistrar=self.registrarPeriodo,
            comandoEditar=self.editarPeriodo,
            nombreEstilo="Periodos"
        )

        self.panelPeriodos.pack(
            fill="both",
            expand=True
        )

        self.cargarPeriodos()
    
    def editarPeriodo(self):

        seleccion = self.panelPeriodos.obtenerSeleccion()

        if not seleccion:

            messagebox.showwarning(
                "Seleccionar período",
                "Selecciona un período de la tabla.",
                parent=self.contenedor.winfo_toplevel()
            )

            return

        nombre = str(seleccion[0])

        periodo = self.gestionPeriodo.gestor.buscarPeriodo(
            nombre
        )

        if periodo is None:

            messagebox.showwarning(
                "Período no encontrado",
                "Actualiza la tabla.",
                parent=self.contenedor.winfo_toplevel()
            )

            self.cargarPeriodos()

            return

        self.registrarPeriodo(periodo)

    def registrarPeriodo(self, periodo=None):

        editando = periodo is not None

        titulo = (
            "Editar período"
            if editando
            else "Registrar período"
        )

        descripcion = (
            "Modifica las fechas y los parciales del período."
            if editando
            else "Completa la información del nuevo período académico."
        )

        ventana = FormularioBase(
            self.contenedor,
            titulo=titulo,
            descripcion=descripcion,
            ancho=500,
            alto=480
        )

        formulario = ventana.formulario

        entradaNombre = ventana.crearCampo(
            formulario,
            "Nombre del período"
        )

        marcoFechas = tk.Frame(
            formulario,
            bg=self.blanco
        )

        marcoFechas.pack(fill="x")

        marcoFechas.grid_columnconfigure(
            0, weight=1, uniform="fechas"
        )

        marcoFechas.grid_columnconfigure(
            1, weight=1, uniform="fechas"
        )

        marcoInicio = tk.Frame(
            marcoFechas,
            bg=self.blanco
        )

        marcoInicio.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8)
        )

        marcoFin = tk.Frame(
            marcoFechas,
            bg=self.blanco
        )

        marcoFin.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(8, 0)
        )

        entradaInicio = ventana.crearCampo(
            marcoInicio,
            "Fecha de inicio"
        )

        entradaFin = ventana.crearCampo(
            marcoFin,
            "Fecha de finalización"
        )

        tk.Label(
            formulario,
            text="Formato de fechas: dd/mm/aaaa",
            font=("Segoe UI", 9),
            bg=self.blanco,
            fg=self.textoSecundario
        ).pack(
            anchor="w",
            pady=(0, 12)
        )

        tk.Label(
            formulario,
            text="Cantidad de parciales",
            font=("Segoe UI", 11, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        entradaParciales = tk.Spinbox(
            formulario,
            from_=1,
            to=20,
            width=12,
            font=("Segoe UI", 11),
            bg=self.fondo,
            fg=self.texto,
            buttonbackground=self.verdeSuave,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.borde,
            highlightcolor=self.verdeClaro
        )

        entradaParciales.pack(
            anchor="w",
            ipady=6
        )

        if editando:

            entradaNombre.insert(
                0, periodo.nombre
            )

            entradaNombre.configure(
                state="readonly",
                readonlybackground=self.fondo
            )

            entradaInicio.insert(
                0, periodo.tiempoInicio
            )

            entradaFin.insert(
                0, periodo.tiempoFin
            )

            entradaParciales.delete(0, tk.END)

            entradaParciales.insert(
                0, str(periodo.parciales)
            )

        if not editando:

            entradaNombre.bind(
                "<KeyRelease>",
                lambda evento: ventana.filtrarCampo(
                    entradaNombre,
                    "0123456789-",
                    6
                )
            )

        entradaInicio.bind(
            "<KeyRelease>",
            lambda evento: ventana.filtrarCampo(
                entradaInicio,
                "0123456789/",
                10
            )
        )

        entradaFin.bind(
            "<KeyRelease>",
            lambda evento: ventana.filtrarCampo(
                entradaFin,
                "0123456789/",
                10
            )
        )

        entradaParciales.bind(
            "<KeyRelease>",
            lambda evento: ventana.filtrarCampo(
                entradaParciales,
                "0123456789",
                2
            )
        )

        ventana.crearBotones(
            textoGuardar=(
                "Guardar cambios"
                if editando
                else "Guardar período"
            ),
            comandoGuardar=lambda: self.guardarPeriodo(
                ventana,
                entradaNombre.get(),
                entradaInicio.get(),
                entradaFin.get(),
                entradaParciales.get(),
                periodo=periodo
            )
        )

        ventana.mostrar(
            entradaInicio if editando else entradaNombre
        )

    def guardarPeriodo(
        self,
        ventana,
        nombre,
        inicio,
        fin,
        parciales,
        periodo=None
    ):

        nombre = nombre.strip()
        inicio = inicio.strip()
        fin = fin.strip()

        if not nombre or not inicio or not fin or not parciales.strip():

            messagebox.showwarning(
                "Campos incompletos",
                "Completa todos los campos obligatorios.",
                parent=ventana
            )

            return

        if periodo is None and not re.fullmatch(r"[0-9]{4}-[1-9]", nombre):

            messagebox.showwarning(
                "Nombre incorrecto",
                "Utiliza el formato AAAA-N. Ejemplo: 2027-2.",
                parent=ventana
            )

            return

        periodos = self.gestionPeriodo.gestor.periodos.values()

        if periodo is None and any(p.nombre == nombre for p in periodos):

            messagebox.showwarning(
                "Período duplicado",
                "Ya existe un período con ese nombre.",
                parent=ventana
            )

            return

        try:

            for fecha in (inicio, fin):

                if not re.fullmatch(
                    r"[0-9]{2}/[0-9]{2}/[0-9]{4}",
                    fecha
                ):
                    raise ValueError

            fechaInicio = datetime.strptime(
                inicio, "%d/%m/%Y"
            )

            fechaFin = datetime.strptime(
                fin, "%d/%m/%Y"
            )

        except ValueError:

            messagebox.showwarning(
                "Fecha incorrecta",
                "Ingresa fechas válidas con el formato dd/mm/aaaa.",
                parent=ventana
            )

            return

        if fechaFin <= fechaInicio:

            messagebox.showwarning(
                "Fechas incorrectas",
                "La fecha de fin debe ser posterior a la de inicio.",
                parent=ventana
            )

            return

        try:

            parciales = int(parciales)

            if not 1 <= parciales <= 20:
                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Cantidad incorrecta",
                "Ingresa una cantidad de parciales entre 1 y 20.",
                parent=ventana
            )

            return

        if periodo is not None:
            try:
                self.gestionPeriodo.ActualizarPeriodo(
                    periodo.nombre, inicio, fin, parciales
                )
            except (ValueError, OSError) as error:
                messagebox.showwarning("Edición incorrecta", str(error), parent=ventana)
                return
            self.cargarPeriodos()
            messagebox.showinfo("Edición exitosa", "El período se actualizó correctamente.", parent=ventana)
            ventana.destroy()
            return

        periodo = self.gestionPeriodo.AsignarPeriodo(
            nombre=nombre,
            tiempoInicio=inicio,
            tiempoFin=fin,
            parciales=parciales,
            asignaturas=[]
        )

        if periodo is None:

            messagebox.showwarning(
                "Registro incorrecto",
                "No se pudo registrar el período. "
                "Comprueba que el nombre no esté registrado.",
                parent=ventana
            )

            return

        self.cargarPeriodos()

        messagebox.showinfo(
            "Registro exitoso",
            "El período se registró correctamente.",
            parent=ventana
        )

        ventana.destroy()

    def cargarPeriodos(self):

        periodos = self.gestionPeriodo.gestor.periodos.values()

        registros = [
            (
                periodo.nombre,
                periodo.tiempoInicio,
                periodo.tiempoFin,
                periodo.parciales
            )
            for periodo in periodos
        ]

        self.panelPeriodos.cargarRegistros(registros)

    def mostrarCarreras(self):

        encabezados = {
            "nombre": "Nombre de la carrera",
            "niveles": "Cantidad de niveles"
        }

        self.panelCarreras = PanelRegistros(
            self.panelPestana,
            tituloResumen="CARRERAS REGISTRADAS",
            tituloTabla="Carreras registradas",
            textoRegistrar="+ Registrar carrera",
            encabezados=encabezados,
            comandoRegistrar=self.registrarCarrera,
            comandoEditar=self.editarCarrera,
            nombreEstilo="Carreras"
        )

        self.panelCarreras.pack(
            fill="both",
            expand=True
        )

        self.cargarCarreras()

    def cargarCarreras(self):

        carreras = GestorAcademico.cargarCarreras()

        registros = [
            (
                nombre,
                datos["cantidadNiveles"]
            )
            for nombre, datos in carreras.items()
        ]

        self.panelCarreras.cargarRegistros(registros)

    def registrarCarrera(self, carrera=None):

        editando = carrera is not None

        ventana = FormularioBase(
            self.contenedor,
            titulo="Editar carrera" if editando else "Registrar carrera",
            descripcion=(
                "Modifica el nombre y la cantidad de niveles de la carrera."
                if editando
                else "Completa la información de la nueva carrera."
            ),
            ancho=500,
            alto=380
        )

        formulario = ventana.formulario

        entradaNombre = ventana.crearCampo(
            formulario,
            "Nombre de la carrera"
        )

        tk.Label(
            formulario,
            text="Cantidad de niveles",
            font=("Segoe UI", 11, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        entradaNiveles = tk.Spinbox(
            formulario,
            from_=1,
            to=16,
            width=12,
            font=("Segoe UI", 11),
            bg=self.fondo,
            fg=self.texto,
            buttonbackground=self.verdeSuave,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.borde,
            highlightcolor=self.verdeClaro
        )

        entradaNiveles.pack(
            anchor="w",
            ipady=6
        )

        tk.Label(
            formulario,
            text="Cantidad permitida: de 1 a 16 niveles.",
            font=("Segoe UI", 9),
            bg=self.blanco,
            fg=self.textoSecundario
        ).pack(
            anchor="w",
            pady=(5, 0)
        )

        if editando:

            entradaNombre.insert(0, carrera)

            entradaNiveles.delete(0, tk.END)

            entradaNiveles.insert(
                0,
                GestorAcademico.carreras[carrera]["cantidadNiveles"]
            )

        entradaNiveles.bind(
            "<KeyRelease>",
            lambda evento: ventana.filtrarCampo(
                entradaNiveles,
                "0123456789",
                2
            )
        )

        ventana.crearBotones(
            textoGuardar=(
                "Guardar cambios"
                if editando
                else "Guardar carrera"
            ),
            comandoGuardar=lambda: self.guardarCarrera(
                ventana,
                entradaNombre.get(),
                entradaNiveles.get(),
                carrera=carrera
            )
        )

        ventana.mostrar(
            entradaNiveles if editando else entradaNombre
        )

    def guardarCarrera(
        self,
        ventana,
        nombre,
        niveles,
        carrera=None
    ):

        nombre = nombre.strip()

        if not nombre or not niveles.strip():

            messagebox.showwarning(
                "Campos incompletos",
                "Completa todos los campos obligatorios.",
                parent=ventana
            )

            return

        try:

            niveles = int(niveles)

            if not 1 <= niveles <= 16:
                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Cantidad incorrecta",
                "Ingresa una cantidad de niveles entre 1 y 16.",
                parent=ventana
            )

            return

        GestorAcademico.asegurarCargado()

        carreras = GestorAcademico.carreras

        if any(
            registrada.casefold() == nombre.casefold()
            and registrada != carrera
            for registrada in carreras
        ):

            messagebox.showwarning(
                "Carrera duplicada",
                "Ya existe una carrera con ese nombre.",
                parent=ventana
            )

            return

        GestorAcademico.asegurarCargado()

        for curso in GestorAcademico.cursos.values():

            if str(curso.carrera).casefold() == nombre.casefold():

                if int(curso.nivel) > niveles:

                    messagebox.showwarning(
                        "Cantidad incorrecta",
                        "Existen cursos con niveles superiores "
                        "a la cantidad ingresada.",
                        parent=ventana
                    )

                    return

        if carrera is not None:

            asignaturas = carreras.get(
                carrera, {}
            ).get("asignaturas", [])

            if any(
                int(asignatura["nivel"]) > niveles
                for asignatura in asignaturas
            ):

                messagebox.showwarning(
                    "Advertencia",
                    "No puede reducir la cantidad de niveles "
                    "porque existen asignaturas en niveles superiores.",
                    parent=ventana
                )

                return

        datosAnteriores = carreras.copy()

        datosCarrera = carreras.get(carrera, {}).copy()

        datosCarrera["cantidadNiveles"] = niveles

        datosCarrera.setdefault("asignaturas", [])

        if carrera is not None and carrera != nombre:
            carreras.pop(carrera, None)

        carreras[nombre] = datosCarrera

        try:

            GestorAcademico.guardarCarreras()

        except OSError as error:

            carreras.clear()
            carreras.update(datosAnteriores)

            messagebox.showerror(
                "Error al guardar",
                str(error),
                parent=ventana
            )

            return

        Eventos.notificar("Actualizar carrera", f"Carrera: {nombre}")

        if self.pestanaActiva == "Carreras":
            self.cargarCarreras()

        messagebox.showinfo(
            "Operación exitosa",
            (
                "La carrera se actualizó correctamente."
                if carrera is not None
                else "La carrera se registró correctamente."
            ),
            parent=ventana
        )

        ventana.destroy()

    def editarCarrera(self):

        seleccion = self.panelCarreras.obtenerSeleccion()

        if not seleccion:

            messagebox.showwarning(
                "Seleccionar carrera",
                "Selecciona una carrera de la tabla.",
                parent=self.contenedor.winfo_toplevel()
            )

            return

        nombre = str(seleccion[0])

        if nombre not in GestorAcademico.carreras:

            messagebox.showwarning(
                "Carrera no encontrada",
                "Actualiza la tabla.",
                parent=self.contenedor.winfo_toplevel()
            )

            self.cargarCarreras()

            return

        self.registrarCarrera(nombre)

    def mostrarCursos(self):

        self.carreraSeleccionada = None

        for componente in self.panelPestana.winfo_children():
            componente.destroy()

        self.crearSelectorPeriodo(
            self.panelPestana
        )

        encabezados = {
            "carrera": "Carrera",
            "niveles": "Niveles",
            "cursos": "Cantidad de cursos"
        }

        self.panelCursos = PanelRegistros(
            self.panelPestana,
            tituloResumen="CURSOS REGISTRADOS",
            tituloTabla="Resumen de carreras",
            textoRegistrar="Ver cursos",
            encabezados=encabezados,
            comandoRegistrar=self.seleccionarCarrera,
            nombreEstilo="ResumenCursos"
        )

        self.panelCursos.pack(
            fill="both",
            expand=True
        )

        self.cargarCursos()

        self.panelCursos.tabla.tabla.bind(
            "<ButtonRelease-1>",
            self.seleccionarCarrera
        )

    def cargarCursos(self):

        carreras = GestorAcademico.cargarCarreras()

        cursos = self.obtenerCursosPeriodo()

        registros = []
        totalCursos = 0

        for nombre, datos in carreras.items():

            cantidadCursos = sum(
                len(curso.get("paralelos", []))
                for curso in cursos
                if curso.get("carrera", "").casefold()
                == nombre.casefold()
            )

            registros.append((
                nombre,
                datos["cantidadNiveles"],
                cantidadCursos
            ))

            totalCursos += cantidadCursos

        self.panelCursos.cargarRegistros(registros)

        self.panelCursos.actualizarCantidad(totalCursos)

    def seleccionarCarrera(self, evento=None):

        if evento is not None:

            tabla = self.panelCursos.tabla.tabla

            fila = tabla.identify_row(evento.y)

            if not fila:
                return

            tabla.selection_set(fila)

        seleccion = self.panelCursos.obtenerSeleccion()

        if not seleccion:
            return

        self.carreraSeleccionada = str(seleccion[0])

        self.mostrarCursosCarrera()

    def mostrarCursosCarrera(self):

        for componente in self.panelPestana.winfo_children():
            componente.destroy()

        barraSuperior = tk.Frame(
            self.panelPestana,
            bg=self.fondo
        )

        barraSuperior.pack(
            fill="x",
            pady=(0, 12)
        )

        botonRegresar = BotonRedondeado(
            barraSuperior,
            texto="← Regresar",
            comando=self.mostrarCursos,
            colorFondo=self.verdeSuave,
            colorHover=self.borde,
            colorTexto=self.texto,
            alineacion="center"
        )

        botonRegresar.configure(width=120)

        botonRegresar.pack(side="left")

        encabezados = {
            "carrera": "Carrera",
            "nivel": "Nivel",
            "paralelo": "Paralelo",
            "estudiantes": "estudiantes",
            "estado": "Estado"
        }

        self.panelCursosCarrera = PanelRegistros(
            self.panelPestana,
            tituloResumen=(
                f"CURSOS DE "
                f"{self.carreraSeleccionada.upper()}"
            ),
            tituloTabla="Cursos registrados",
            textoRegistrar="+ Registrar cursos",
            encabezados=encabezados,
            comandoRegistrar=self.registrarCursos,
            comandoEditar=self.editarCurso,
            nombreEstilo="DetalleCursos",
            comandoAdicional=self.registrarEstudiantes,
            textoAdicional="Estudiantes"
        )

        self.panelCursosCarrera.pack(
            fill="both",
            expand=True
        )

        self.cargarCursosCarrera()

    def cargarCursosCarrera(self):

        cursos = self.obtenerCursosPeriodo(
            self.carreraSeleccionada
        )

        registros = []

        cursos = sorted(
            cursos,
            key=lambda curso: int(curso["nivel"])
        )

        for curso in cursos:

            paralelos = sorted(
                curso.get("paralelos", [])
            )

            for paralelo in paralelos:

                estudiantes, estado = (
                    self.obtenerResumenEstudiantes(
                        curso,
                        paralelo
                    )
                )

                registros.append(
                    (
                        curso["carrera"],
                        curso["nivel"],
                        paralelo,
                        estudiantes,
                        estado
                    )
                )

        self.panelCursosCarrera.cargarRegistros(
            registros
        )

    def registrarCursos(self):

        carreras = GestorAcademico.cargarCarreras()
        carrera = self.carreraSeleccionada

        if carrera not in carreras:
            messagebox.showwarning(
                "Advertencia",
                "La carrera seleccionada no existe."
            )
            return

        cantidadNiveles = carreras[carrera]["cantidadNiveles"]

        ventana = FormularioBase(
            self.contenedor,
            titulo="Registrar cursos",
            descripcion="Define los paralelos correspondientes al nivel.",
            ancho=560,
            alto=680
        )

        formulario = ventana.formulario

        entradaPeriodo = ventana.crearCampo(
            formulario,
            "Período académico"
        )

        entradaPeriodo.insert(
            0,
            self.periodoSeleccionado
        )

        entradaPeriodo.config(state="readonly")

        entradaCarrera = ventana.crearCampo(
            formulario,
            "Carrera"
        )

        entradaCarrera.insert(0, carrera)
        entradaCarrera.config(state="readonly")

        contenedorOpciones = tk.Frame(
            formulario,
            bg=self.blanco
        )

        contenedorOpciones.pack(fill="x", pady=(0, 15))

        contenedorOpciones.columnconfigure(0, weight=1)
        contenedorOpciones.columnconfigure(1, weight=1)

        tk.Label(
            contenedorOpciones,
            text="Nivel",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w")

        tk.Label(
            contenedorOpciones,
            text="Cantidad de paralelos",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=1, sticky="w")

        entradaNivel = ttk.Combobox(
            contenedorOpciones,
            values=list(range(1, cantidadNiveles + 1)),
            state="readonly",
            font=("Segoe UI", 11),
            height=16
        )

        entradaNivel.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(0, 8),
            pady=(5, 0),
            ipady=5
        )

        entradaNivel.current(0)

        entradaParalelos = ttk.Combobox(
            contenedorOpciones,
            values=list(range(1, 9)),
            state="readonly",
            font=("Segoe UI", 11)
        )

        entradaParalelos.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=(8, 0),
            pady=(5, 0),
            ipady=5
        )

        entradaParalelos.current(0)

        entradaNivel.bind(
            "<MouseWheel>",
            lambda evento: "break"
        )

        entradaParalelos.bind(
            "<MouseWheel>",
            lambda evento: "break"
        )

        tk.Label(
            formulario,
            text="Paralelos que se generarán",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(5, 10))

        contenedorParalelos = tk.Frame(
            formulario,
            bg=self.blanco
        )

        contenedorParalelos.pack(fill="x")

        entradaParalelos.bind(
            "<<ComboboxSelected>>",
            lambda evento: self.generarCamposParalelos(
                contenedorParalelos,
                int(entradaParalelos.get())
            )
        )

        self.generarCamposParalelos(
            contenedorParalelos,
            1
        )

        ventana.crearBotones(
            textoGuardar="Guardar cursos",
            comandoGuardar=lambda: self.guardarCursos(
                ventana,
                carrera,
                entradaNivel.get(),
                entradaParalelos.get()
            )
        )

        ventana.mostrar(entradaNivel)

    def generarCamposParalelos(self, contenedor, cantidad):

        for componente in contenedor.winfo_children():
            componente.destroy()

        for columna in range(4):
            contenedor.columnconfigure(
                columna,
                weight=1,
                uniform="paralelos"
            )

        for indice in range(cantidad):

            paralelo = chr(65 + indice)

            tarjeta = tk.Frame(
                contenedor,
                bg=self.verdeSuave
            )

            tarjeta.grid(
                row=indice // 4,
                column=indice % 4,
                sticky="ew",
                padx=4,
                pady=4
            )

            tk.Label(
                tarjeta,
                text=paralelo,
                bg=self.verdeSuave,
                fg=self.texto,
                font=("Segoe UI", 18, "bold")
            ).pack(pady=(8, 0))

            tk.Label(
                tarjeta,
                text="Paralelo",
                bg=self.verdeSuave,
                fg=self.textoSecundario,
                font=("Segoe UI", 9)
            ).pack(pady=(0, 8))

    def guardarCursos(self, ventana, carrera, nivel, cantidad):

        periodo = self.periodoSeleccionado

        GestorAcademico.asegurarCargado()

        carreras = GestorAcademico.cargarCarreras()

        if not periodo or periodo not in GestorAcademico.periodos:

            messagebox.showwarning(
                "Advertencia",
                "El período seleccionado no es válido.",
                parent=ventana
            )
            return

        if carrera not in carreras:

            messagebox.showwarning(
                "Advertencia",
                "La carrera seleccionada no existe.",
                parent=ventana
            )
            return

        try:
            nivel = int(nivel)
            cantidad = int(cantidad)

        except ValueError:

            messagebox.showwarning(
                "Advertencia",
                "Ingrese valores válidos.",
                parent=ventana
            )
            return

        cantidadNiveles = carreras[carrera]["cantidadNiveles"]

        if not 1 <= nivel <= cantidadNiveles:

            messagebox.showwarning(
                "Advertencia",
                "El nivel seleccionado no es válido.",
                parent=ventana
            )
            return

        if not 1 <= cantidad <= 8:

            messagebox.showwarning(
                "Advertencia",
                "La cantidad de paralelos debe estar entre 1 y 8.",
                parent=ventana
            )
            return

        datos = GestorEstructuraAcademica.cargarDatos()

        existe = any(
            registro.get("periodo") == periodo
            and registro.get("carrera", "").casefold()
            == carrera.casefold()
            and str(registro.get("nivel")) == str(nivel)
            for registro in datos
        )

        if existe:

            messagebox.showwarning(
                "Cursos existentes",
                "Este nivel ya tiene paralelos registrados "
                "en el período seleccionado.",
                parent=ventana
            )
            return

        paralelos = [
            chr(65 + indice)
            for indice in range(cantidad)
        ]

        nuevoRegistro = {
            "periodo": periodo,
            "carrera": carrera,
            "nivel": str(nivel),
            "cantidadParalelos": cantidad,
            "paralelos": paralelos,
            "materias": []
        }

        datos.append(nuevoRegistro)

        try:

            GestorEstructuraAcademica.guardarDatos(datos)

        except OSError as error:

            messagebox.showerror(
                "Error",
                f"No se pudieron guardar los cursos: {error}",
                parent=ventana
            )
            return

        Eventos.notificar("Crear cursos", f"Carrera: {carrera}, Nivel: {nivel}, Paralelos: {cantidad}")
        self.cargarCursosCarrera()

        messagebox.showinfo(
            "Registro exitoso",
            f"Se registraron {cantidad} paralelos "
            f"en el período {periodo}.",
            parent=ventana
        )

        ventana.destroy()

    def crearSelectorPeriodo(self, contenedor, comandoCambio=None):

        GestorAcademico.asegurarCargado()

        periodos = sorted(
            GestorAcademico.periodos.keys(),
            reverse=True
        )

        barraPeriodo = tk.Frame(
            contenedor,
            bg=self.fondo
        )

        barraPeriodo.pack(
            fill="x",
            pady=(0, 15)
        )

        tk.Label(
            barraPeriodo,
            text="Período académico:",
            bg=self.fondo,
            fg=self.texto,
            font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=(0, 12))

        self.selectorPeriodo = ttk.Combobox(
            barraPeriodo,
            values=periodos,
            state="readonly",
            font=("Segoe UI", 11),
            width=18
        )

        self.selectorPeriodo.pack(
            side="left",
            ipady=5
        )

        if periodos:

            if self.periodoSeleccionado not in periodos:
                self.periodoSeleccionado = periodos[0]

            self.selectorPeriodo.set(
                self.periodoSeleccionado
            )

        else:

            self.periodoSeleccionado = None

            self.selectorPeriodo.set(
                "Sin períodos"
            )

            self.selectorPeriodo.config(
                state="disabled"
            )

        self.selectorPeriodo.bind(
            "<MouseWheel>",
            lambda evento: "break"
        )

        self.selectorPeriodo.bind(
            "<<ComboboxSelected>>",
            comandoCambio or self.cambiarPeriodoCursos
        )

    def cambiarPeriodoCursos(self, evento=None):

        self.periodoSeleccionado = (
            self.selectorPeriodo.get()
        )

        self.carreraSeleccionada = None

        self.mostrarCursos()

    def obtenerCursosPeriodo(self, carrera=None, periodo=None):

        if periodo is None:

            periodo = self.periodoSeleccionado

        datos = GestorEstructuraAcademica.cargarDatos()

        registros = []

        if not periodo:

            return registros

        for registro in datos:

            if registro.get("periodo") != periodo:

                continue

            if carrera is not None:

                if (
                    registro.get("carrera", "").casefold()
                    != carrera.casefold()
                ):

                    continue

            registros.append(registro)

        return registros
    
    def editarCurso(self):

        if not self.periodoSeleccionado:

            messagebox.showwarning(
                "Advertencia",
                "Debe seleccionar un período académico."
            )
            return

        registros = self.obtenerCursosPeriodo()

        if not registros:

            messagebox.showwarning(
                "Advertencia",
                "No existen cursos registrados en este período."
            )
            return

        carreras = sorted({
            registro["carrera"]
            for registro in registros
        })

        ventana = FormularioBase(
            self.contenedor,
            titulo="Editar cursos",
            descripcion="Modifica los paralelos del nivel seleccionado.",
            ancho=560,
            alto=700
        )

        formulario = ventana.formulario

        entradaPeriodo = ventana.crearCampo(
            formulario,
            "Período académico"
        )

        entradaPeriodo.insert(0, self.periodoSeleccionado)
        entradaPeriodo.config(state="readonly")

        tk.Label(
            formulario,
            text="Carrera",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        entradaCarrera = ttk.Combobox(
            formulario,
            values=carreras,
            state="readonly",
            font=("Segoe UI", 11)
        )

        entradaCarrera.pack(
            fill="x",
            ipady=5,
            pady=(5, 15)
        )

        contenedorOpciones = tk.Frame(
            formulario,
            bg=self.blanco
        )

        contenedorOpciones.pack(fill="x")

        contenedorOpciones.columnconfigure(0, weight=1)
        contenedorOpciones.columnconfigure(1, weight=1)

        tk.Label(
            contenedorOpciones,
            text="Nivel",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w")

        tk.Label(
            contenedorOpciones,
            text="Cantidad de paralelos",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=1, sticky="w")

        entradaNivel = ttk.Combobox(
            contenedorOpciones,
            state="readonly",
            font=("Segoe UI", 11)
        )

        entradaNivel.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(0, 8),
            pady=5,
            ipady=5
        )

        entradaParalelos = ttk.Combobox(
            contenedorOpciones,
            values=list(range(1, 9)),
            state="readonly",
            font=("Segoe UI", 11)
        )

        entradaParalelos.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=(8, 0),
            pady=5,
            ipady=5
        )

        cantidadActual = tk.Label(
            formulario,
            bg=self.verdeSuave,
            fg=self.texto,
            font=("Segoe UI", 11, "bold"),
            pady=12
        )

        cantidadActual.pack(
            fill="x",
            pady=15
        )

        tk.Label(
            formulario,
            text="Paralelos después de la modificación",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(0, 10))

        contenedorParalelos = tk.Frame(
            formulario,
            bg=self.blanco
        )

        contenedorParalelos.pack(fill="x")

        def actualizarNiveles(evento=None):

            cursos = self.obtenerCursosPeriodo(
                entradaCarrera.get()
            )

            niveles = sorted(
                {int(curso["nivel"]) for curso in cursos}
            )

            entradaNivel.config(values=niveles)

            if niveles:
                entradaNivel.current(0)
                actualizarCantidad()

        def actualizarCantidad(evento=None):

            cursos = self.obtenerCursosPeriodo(
                entradaCarrera.get()
            )

            for curso in cursos:

                if str(curso["nivel"]) == entradaNivel.get():

                    cantidad = len(curso["paralelos"])

                    cantidadActual.config(
                        text=f"Cantidad actual de paralelos: {cantidad}"
                    )

                    entradaParalelos.set(cantidad)

                    actualizarVista()

                    break

        def actualizarVista(evento=None):

            self.generarCamposParalelos(
                contenedorParalelos,
                int(entradaParalelos.get())
            )

        entradaCarrera.bind(
            "<<ComboboxSelected>>",
            actualizarNiveles
        )

        entradaNivel.bind(
            "<<ComboboxSelected>>",
            actualizarCantidad
        )

        entradaParalelos.bind(
            "<<ComboboxSelected>>",
            actualizarVista
        )

        for entrada in (
            entradaCarrera,
            entradaNivel,
            entradaParalelos
        ):
            entrada.bind(
                "<MouseWheel>",
                lambda evento: "break"
            )

        entradaCarrera.current(0)

        actualizarNiveles()

        ventana.crearBotones(
            textoGuardar="Guardar cambios",
            comandoGuardar=lambda: self.guardarEdicionCursos(
                ventana,
                entradaPeriodo.get(),
                entradaCarrera.get(),
                entradaNivel.get(),
                entradaParalelos.get()
            )
        )

        ventana.mostrar(entradaCarrera)

    def guardarEdicionCursos(
        self,
        ventana,
        periodo,
        carrera,
        nivel,
        cantidad
    ):

        try:
            cantidad = int(cantidad)

        except ValueError:

            messagebox.showwarning(
                "Advertencia",
                "Ingrese una cantidad válida.",
                parent=ventana
            )
            return

        if not 1 <= cantidad <= 8:

            messagebox.showwarning(
                "Advertencia",
                "La cantidad debe estar entre 1 y 8.",
                parent=ventana
            )
            return

        datos = GestorEstructuraAcademica.cargarDatos()

        registro = next(
            (
                curso for curso in datos
                if curso.get("periodo") == periodo
                and curso.get("carrera") == carrera
                and str(curso.get("nivel")) == str(nivel)
            ),
            None
        )

        if registro is None:

            messagebox.showwarning(
                "Advertencia",
                "No se encontró el curso seleccionado.",
                parent=ventana
            )
            return

        paralelosActuales = registro.get("paralelos", [])

        nuevosParalelos = [
            chr(65 + indice)
            for indice in range(cantidad)
        ]

        if paralelosActuales == nuevosParalelos:

            messagebox.showinfo(
                "Información",
                "No se realizaron cambios.",
                parent=ventana
            )
            return

        paralelosEliminados = [
            paralelo
            for paralelo in paralelosActuales
            if paralelo not in nuevosParalelos
        ]

        if paralelosEliminados:

            if registro.get("materias"):

                messagebox.showwarning(
                    "Advertencia",
                    "No se pueden retirar paralelos de un nivel "
                    "que tiene asignaturas registradas.",
                    parent=ventana
                )
                return

            confirmar = messagebox.askyesno(
                "Confirmar modificación",
                "Se retirarán los siguientes paralelos: "
                + ", ".join(paralelosEliminados)
                + ".\n\n¿Desea continuar?",
                parent=ventana
            )

            if not confirmar:
                return

        registro["cantidadParalelos"] = cantidad

        registro["paralelos"] = nuevosParalelos

        try:

            GestorEstructuraAcademica.guardarDatos(datos)

        except OSError as error:

            messagebox.showerror(
                "Error",
                f"No se pudieron guardar los cambios: {error}",
                parent=ventana
            )
            return

        self.mostrarCursos()

        messagebox.showinfo(
            "Edición exitosa",
            "Los cursos se actualizaron correctamente.",
            parent=ventana
        )

        ventana.destroy()

    def mostrarAsignaturas(self):

        self.carreraAsignaturasSeleccionada = None

        for componente in self.panelPestana.winfo_children():
            componente.destroy()

        encabezados = {
            "carrera": "Carrera",
            "niveles": "Niveles",
            "asignaturas": "Cantidad de asignaturas"
        }

        self.panelAsignaturas = PanelRegistros(
            self.panelPestana,
            tituloResumen="ASIGNATURAS REGISTRADAS",
            tituloTabla="Resumen de carreras",
            textoRegistrar="Ver asignaturas",
            encabezados=encabezados,
            comandoRegistrar=self.seleccionarCarreraAsignaturas,
            nombreEstilo="ResumenAsignaturas"
        )

        self.panelAsignaturas.pack(
            fill="both",
            expand=True
        )

        self.cargarAsignaturas()

        self.panelAsignaturas.tabla.tabla.bind(
            "<ButtonRelease-1>",
            self.seleccionarCarreraAsignaturas
        )

    def cargarAsignaturas(self):

        carreras = GestorAcademico.cargarCarreras()

        registros = []

        totalAsignaturas = 0

        for nombre, datos in carreras.items():

            cantidadAsignaturas = len(
                datos.get("asignaturas", [])
            )

            registros.append((
                nombre,
                datos["cantidadNiveles"],
                cantidadAsignaturas
            ))

            totalAsignaturas += cantidadAsignaturas

        self.panelAsignaturas.cargarRegistros(
            registros
        )

        self.panelAsignaturas.actualizarCantidad(
            totalAsignaturas
        )

    def seleccionarCarreraAsignaturas(self, evento=None):

        if evento is not None:

            tabla = self.panelAsignaturas.tabla.tabla

            fila = tabla.identify_row(evento.y)

            if not fila:
                return

            tabla.selection_set(fila)

        seleccion = self.panelAsignaturas.obtenerSeleccion()

        if not seleccion:
            return

        self.carreraAsignaturasSeleccionada = str(
            seleccion[0]
        )

        self.mostrarAsignaturasCarrera()

    def mostrarAsignaturasCarrera(self):

        for componente in self.panelPestana.winfo_children():
            componente.destroy()

        barraSuperior = tk.Frame(
            self.panelPestana,
            bg=self.fondo
        )

        barraSuperior.pack(
            fill="x",
            pady=(0, 12)
        )

        botonRegresar = BotonRedondeado(
            barraSuperior,
            texto="← Regresar",
            comando=self.mostrarAsignaturas,
            colorFondo=self.verdeSuave,
            colorHover=self.borde,
            colorTexto=self.texto,
            alineacion="center"
        )

        botonRegresar.configure(width=120)

        botonRegresar.pack(side="left")

        encabezados = {
            "nombre": "Asignatura",
            "nivel": "Nivel",
            "horas": "Horas semanales",
            "practica": "Práctica-Laboratorio"
        }

        self.panelAsignaturasCarrera = PanelRegistros(
            self.panelPestana,
            tituloResumen=(
                f"ASIGNATURAS DE "
                f"{self.carreraAsignaturasSeleccionada.upper()}"
            ),
            tituloTabla="Asignaturas registradas",
            textoRegistrar="+ Registrar asignatura",
            encabezados=encabezados,
            comandoRegistrar=self.registrarAsignatura,
            comandoEditar=self.editarAsignatura,
            nombreEstilo="DetalleAsignaturas"
        )

        self.panelAsignaturasCarrera.pack(
            fill="both",
            expand=True
        )

        self.cargarAsignaturasCarrera()

    def cargarAsignaturasCarrera(self):

        carreras = GestorAcademico.cargarCarreras()

        carrera = carreras.get(
            self.carreraAsignaturasSeleccionada,
            {}
        )

        asignaturas = carrera.get(
            "asignaturas",
            []
        )

        asignaturas = sorted(
            asignaturas,
            key=lambda asignatura: (
                int(asignatura["nivel"]),
                asignatura["nombre"].casefold()
            )
        )

        registros = []

        for asignatura in asignaturas:

            registros.append((
                asignatura["nombre"],
                asignatura["nivel"],
                asignatura["horasSemanales"],
                "Sí" if asignatura["requierePractica"] else "No"
            ))

        self.panelAsignaturasCarrera.cargarRegistros(
            registros
        )

    def registrarAsignatura(self, asignatura=None):

        editando = asignatura is not None

        carrera = self.carreraAsignaturasSeleccionada

        carreras = GestorAcademico.cargarCarreras()

        if carrera not in carreras:

            messagebox.showwarning(
                "Advertencia",
                "La carrera seleccionada no existe."
            )
            return

        cantidadNiveles = carreras[carrera]["cantidadNiveles"]

        ventana = FormularioBase(
            self.contenedor,
            titulo=(
                "Editar asignatura"
                if editando
                else "Registrar asignatura"
            ),
            descripcion=(
                "Modifica la información de la asignatura."
                if editando
                else "Completa la información de la nueva asignatura."
            ),
            ancho=540,
            alto=550
        )

        formulario = ventana.formulario

        entradaCarrera = ventana.crearCampo(
            formulario,
            "Carrera"
        )

        entradaCarrera.insert(0, carrera)

        entradaCarrera.config(state="readonly")

        entradaNombre = ventana.crearCampo(
            formulario,
            "Nombre de la asignatura"
        )

        contenedorOpciones = tk.Frame(
            formulario,
            bg=self.blanco
        )

        contenedorOpciones.pack(
            fill="x",
            pady=(0, 15)
        )

        contenedorOpciones.columnconfigure(0, weight=1)
        contenedorOpciones.columnconfigure(1, weight=1)

        tk.Label(
            contenedorOpciones,
            text="Nivel",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w")

        tk.Label(
            contenedorOpciones,
            text="Horas semanales",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=1, sticky="w")

        entradaNivel = ttk.Combobox(
            contenedorOpciones,
            values=list(range(1, cantidadNiveles + 1)),
            state="readonly",
            font=("Segoe UI", 11)
        )

        entradaNivel.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(0, 8),
            pady=5,
            ipady=5
        )

        entradaNivel.current(0)

        entradaNivel.bind(
            "<MouseWheel>",
            lambda evento: "break"
        )

        entradaHoras = tk.Spinbox(
            contenedorOpciones,
            from_=1,
            to=30,
            font=("Segoe UI", 11),
            bg=self.fondo,
            fg=self.texto,
            buttonbackground=self.verdeSuave,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.borde,
            highlightcolor=self.verdeClaro
        )

        entradaHoras.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=(8, 0),
            pady=5,
            ipady=5
        )

        entradaHoras.bind(
            "<KeyRelease>",
            lambda evento: ventana.filtrarCampo(
                entradaHoras,
                "0123456789",
                2
            )
        )

        tk.Label(
            formulario,
            text="Aula Práctica-Laboratorio",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(5, 8))

        requierePractica = tk.BooleanVar(
            master=ventana,
            value=False
        )

        contenedorPractica = tk.Frame(
            formulario,
            bg=self.blanco
        )

        contenedorPractica.pack(
            fill="x",
            pady=(0, 8)
        )

        for texto, valor in [("Sí", True), ("No", False)]:

            tk.Radiobutton(
                contenedorPractica,
                text=texto,
                variable=requierePractica,
                value=valor,
                bg=self.blanco,
                fg=self.texto,
                activebackground=self.blanco,
                selectcolor=self.verdeSuave,
                font=("Segoe UI", 11)
            ).pack(
                side="left",
                padx=(0, 20)
            )

        tk.Label(
            formulario,
            text=(
                "Indica si la asignatura requiere "
                "un aula práctica o laboratorio."
            ),
            bg=self.blanco,
            fg=self.textoSecundario,
            font=("Segoe UI", 9),
            wraplength=460,
            justify="left"
        ).pack(anchor="w")

        if editando:

            entradaNombre.insert(
                0,
                asignatura["nombre"]
            )

            entradaNivel.set(
                asignatura["nivel"]
            )

            entradaHoras.delete(0, tk.END)

            entradaHoras.insert(
                0,
                asignatura["horasSemanales"]
            )

            requierePractica.set(
                asignatura["requierePractica"]
            )

        ventana.crearBotones(
            textoGuardar=(
                "Guardar cambios"
                if editando
                else "Guardar asignatura"
            ),
            comandoGuardar=lambda: self.guardarAsignatura(
                ventana,
                carrera,
                entradaNombre.get(),
                entradaNivel.get(),
                entradaHoras.get(),
                requierePractica.get(),
                asignatura
            )
        )

        ventana.mostrar(entradaNombre)

    def guardarAsignatura(
        self,
        ventana,
        carrera,
        nombre,
        nivel,
        horas,
        requierePractica,
        asignatura=None
    ):

        nombre = nombre.strip()

        if not nombre:

            messagebox.showwarning(
                "Advertencia",
                "Ingrese el nombre de la asignatura.",
                parent=ventana
            )
            return

        try:

            nivel = int(nivel)
            horas = int(horas)

        except ValueError:

            messagebox.showwarning(
                "Advertencia",
                "Ingrese valores numéricos válidos.",
                parent=ventana
            )
            return

        carreras = GestorAcademico.cargarCarreras()

        if carrera not in carreras:

            messagebox.showwarning(
                "Advertencia",
                "La carrera seleccionada no existe.",
                parent=ventana
            )
            return

        cantidadNiveles = carreras[carrera]["cantidadNiveles"]

        if not 1 <= nivel <= cantidadNiveles:

            messagebox.showwarning(
                "Advertencia",
                "El nivel seleccionado no es válido.",
                parent=ventana
            )
            return

        if not 1 <= horas <= 30:

            messagebox.showwarning(
                "Advertencia",
                "Las horas semanales deben estar entre 1 y 30.",
                parent=ventana
            )
            return

        asignaturas = carreras[carrera].setdefault(
            "asignaturas",
            []
        )

        indiceEditar = None

        if asignatura is not None:

            indiceEditar = next(
                (
                    indice
                    for indice, materia in enumerate(asignaturas)
                    if materia["nombre"].casefold()
                    == asignatura["nombre"].casefold()
                    and str(materia["nivel"])
                    == str(asignatura["nivel"])
                ),
                None
            )

            if indiceEditar is None:

                messagebox.showwarning(
                    "Advertencia",
                    "No se encontró la asignatura seleccionada.",
                    parent=ventana
                )
                return

        existe = any(
            materia["nombre"].casefold() == nombre.casefold()
            and str(materia["nivel"]) == str(nivel)
            and indice != indiceEditar
            for indice, materia in enumerate(asignaturas)
        )

        if existe:

            messagebox.showwarning(
                "Asignatura existente",
                "Ya existe una asignatura con ese nombre "
                "en el nivel seleccionado.",
                parent=ventana
            )
            return

        datosAnteriores = asignaturas.copy()

        nuevaAsignatura = {
            "nombre": nombre,
            "nivel": str(nivel),
            "horasSemanales": horas,
            "requierePractica": bool(requierePractica)
        }

        if indiceEditar is None:

            asignaturas.append(nuevaAsignatura)

        else:

            asignaturas[indiceEditar] = {
                **asignaturas[indiceEditar],
                **nuevaAsignatura
            }

        try:

            GestorAcademico.guardarCarreras()

        except OSError as error:

            carreras[carrera]["asignaturas"] = datosAnteriores

            messagebox.showerror(
                "Error",
                f"No se pudo guardar la asignatura: {error}",
                parent=ventana
            )
            return

        if (
            self.pestanaActiva == "Asignaturas"
            and self.carreraAsignaturasSeleccionada == carrera
        ):
            self.cargarAsignaturasCarrera()

        messagebox.showinfo(
            "Operación exitosa",
            (
                "Asignatura actualizada correctamente."
                if asignatura is not None
                else "Asignatura registrada correctamente."
            ),
            parent=ventana
        )

        ventana.destroy()

    def editarAsignatura(self):

        seleccion = (
            self.panelAsignaturasCarrera.obtenerSeleccion()
        )

        if not seleccion:

            messagebox.showwarning(
                "Advertencia",
                "Seleccione la asignatura que desea editar."
            )
            return

        nombre = str(seleccion[0])
        nivel = str(seleccion[1])

        carreras = GestorAcademico.cargarCarreras()

        carrera = carreras.get(
            self.carreraAsignaturasSeleccionada,
            {}
        )

        asignaturas = carrera.get(
            "asignaturas",
            []
        )

        asignatura = next(
            (
                materia
                for materia in asignaturas
                if materia["nombre"].casefold()
                == nombre.casefold()
                and str(materia["nivel"]) == nivel
            ),
            None
        )

        if asignatura is None:

            messagebox.showwarning(
                "Advertencia",
                "No se encontró la asignatura seleccionada."
            )
            return

        self.registrarAsignatura(asignatura)

    def obtenerAsignaturasNivel(self, carrera, nivel):

        carreras = GestorAcademico.cargarCarreras()

        datosCarrera = carreras.get(carrera, {})

        asignaturas = datosCarrera.get("asignaturas", [])

        return sorted(
            [
                asignatura
                for asignatura in asignaturas
                if str(asignatura["nivel"]) == str(nivel)
            ],
            key=lambda asignatura: asignatura["nombre"].casefold()
        )

    def registrarEstudiantes(self):

        seleccion = self.panelCursosCarrera.obtenerSeleccion()

        if not seleccion:

            messagebox.showwarning(
                "Advertencia",
                "Seleccione un curso de la tabla."
            )
            return

        carrera = str(seleccion[0])
        nivel = str(seleccion[1])
        paralelo = str(seleccion[2])
        periodo = self.periodoSeleccionado

        asignaturas = self.obtenerAsignaturasNivel(
            carrera,
            nivel
        )

        if not asignaturas:

            messagebox.showwarning(
                "Advertencia",
                "No existen asignaturas registradas "
                "para este nivel de la carrera."
            )
            return

        cursos = self.obtenerCursosPeriodo(carrera)

        registro = next(
            (
                curso for curso in cursos
                if str(curso["nivel"]) == nivel
                and paralelo in curso.get("paralelos", [])
            ),
            None
        )

        if registro is None:

            messagebox.showwarning(
                "Advertencia",
                "No se encontró el curso seleccionado."
            )
            return

        ventana = FormularioBase(
            self.contenedor,
            titulo="Cantidad de estudiantes",
            descripcion=(
                "Registra la cantidad de estudiantes "
                "de cada asignatura del curso."
            ),
            ancho=600,
            alto=650
        )

        formulario = ventana.formulario

        contenedorDatos = tk.Frame(
            formulario,
            bg=self.blanco
        )

        contenedorDatos.pack(fill="x")

        contenedorDatos.columnconfigure(0, weight=1)
        contenedorDatos.columnconfigure(1, weight=1)

        datosCurso = [
            ("Período académico", periodo),
            ("Carrera", carrera),
            ("Nivel", nivel),
            ("Paralelo", paralelo)
        ]

        for indice, (titulo, valor) in enumerate(datosCurso):

            contenedorCampo = tk.Frame(
                contenedorDatos,
                bg=self.blanco
            )

            contenedorCampo.grid(
                row=indice // 2,
                column=indice % 2,
                sticky="ew",
                padx=5
            )

            entrada = ventana.crearCampo(
                contenedorCampo,
                titulo
            )

            entrada.insert(0, valor)

            entrada.config(state="readonly")

        tk.Frame(
            formulario,
            bg=self.borde,
            height=1
        ).pack(fill="x", pady=12)

        tk.Label(
            formulario,
            text="Asignaturas del curso",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", pady=(0, 10))

        contenedorLista = tk.Frame(
            formulario,
            bg=self.blanco
        )

        contenedorLista.pack(
            fill="both",
            expand=True
        )

        lienzo = tk.Canvas(
            contenedorLista,
            bg=self.blanco,
            highlightthickness=0
        )

        barraVertical = ttk.Scrollbar(
            contenedorLista,
            orient="vertical",
            command=lienzo.yview
        )

        lienzo.configure(
            yscrollcommand=barraVertical.set
        )

        barraVertical.pack(
            side="right",
            fill="y"
        )

        lienzo.pack(
            side="left",
            fill="both",
            expand=True
        )

        contenedorAsignaturas = tk.Frame(
            lienzo,
            bg=self.blanco
        )

        ventanaCanvas = lienzo.create_window(
            (0, 0),
            window=contenedorAsignaturas,
            anchor="nw"
        )

        contenedorAsignaturas.bind(
            "<Configure>",
            lambda evento: lienzo.configure(
                scrollregion=lienzo.bbox("all")
            )
        )

        lienzo.bind(
            "<Configure>",
            lambda evento: lienzo.itemconfigure(
                ventanaCanvas,
                width=evento.width
            )
        )

        materiasRegistradas = {
            materia["nombre"].casefold(): materia
            for materia in registro.get("materias", [])
        }

        entradasEstudiantes = {}

        for asignatura in asignaturas:

            nombre = asignatura["nombre"]

            fila = tk.Frame(
                contenedorAsignaturas,
                bg=self.verdeSuave
            )

            fila.pack(
                fill="x",
                pady=4
            )

            tk.Label(
                fila,
                text=nombre,
                bg=self.verdeSuave,
                fg=self.texto,
                font=("Segoe UI", 10, "bold"),
                wraplength=270,
                justify="left"
            ).pack(
                side="left",
                padx=12,
                pady=12
            )

            entrada = tk.Entry(
                fila,
                width=7,
                font=("Segoe UI", 11),
                bg=self.blanco,
                fg=self.texto,
                justify="center",
                relief="flat",
                highlightthickness=1,
                highlightbackground=self.borde,
                highlightcolor=self.verdeClaro
            )

            entrada.pack(
                side="right",
                padx=12,
                pady=10,
                ipady=5
            )

            materiaRegistrada = materiasRegistradas.get(
                nombre.casefold(),
                {}
            )

            cantidadAnterior = materiaRegistrada.get(
                "estudiantesPorParalelo",
                {}
            ).get(paralelo)

            if cantidadAnterior is not None:

                entrada.insert(
                    0,
                    cantidadAnterior
                )

            entrada.bind(
                "<KeyRelease>",
                lambda evento, campo=entrada:
                    ventana.filtrarCampo(
                        campo,
                        "0123456789",
                        3
                    )
            )

            entradasEstudiantes[nombre] = entrada

        ventana.crearBotones(
            textoGuardar="Guardar cambios",
            comandoGuardar=lambda: self.guardarEstudiantes(
                ventana,
                periodo,
                carrera,
                nivel,
                paralelo,
                entradasEstudiantes
            )
        )

        ventana.mostrar(
            next(iter(entradasEstudiantes.values()))
        )

    def guardarEstudiantes(
        self,
        ventana,
        periodo,
        carrera,
        nivel,
        paralelo,
        entradasEstudiantes
    ):

        cantidades = {}

        for nombre, entrada in entradasEstudiantes.items():

            valor = entrada.get().strip()

            if not valor:

                messagebox.showwarning(
                    "Advertencia",
                    f"Ingrese la cantidad de estudiantes "
                    f"de {nombre}.",
                    parent=ventana
                )
                return

            try:

                cantidad = int(valor)

            except ValueError:

                messagebox.showwarning(
                    "Advertencia",
                    f"Ingrese una cantidad válida para {nombre}.",
                    parent=ventana
                )
                return

            if not 0 <= cantidad <= 999:

                messagebox.showwarning(
                    "Advertencia",
                    f"La cantidad de estudiantes de {nombre} "
                    "debe estar entre 0 y 999.",
                    parent=ventana
                )
                return

            cantidades[nombre] = cantidad

        datos = GestorEstructuraAcademica.cargarDatos()

        registro = next(
            (
                curso for curso in datos
                if curso.get("periodo") == periodo
                and curso.get("carrera") == carrera
                and str(curso.get("nivel")) == nivel
                and paralelo in curso.get("paralelos", [])
            ),
            None
        )

        if registro is None:

            messagebox.showwarning(
                "Advertencia",
                "No se encontró el curso seleccionado.",
                parent=ventana
            )
            return

        materias = registro.setdefault(
            "materias",
            []
        )

        for nombre, cantidad in cantidades.items():

            materia = next(
                (
                    asignatura for asignatura in materias
                    if asignatura["nombre"].casefold()
                    == nombre.casefold()
                ),
                None
            )

            if materia is None:

                materia = {
                    "nombre": nombre,
                    "estudiantesPorParalelo": {}
                }

                materias.append(materia)

            estudiantes = materia.setdefault(
                "estudiantesPorParalelo",
                {}
            )

            estudiantes[paralelo] = cantidad

        try:

            GestorEstructuraAcademica.guardarDatos(datos)

        except OSError as error:

            messagebox.showerror(
                "Error",
                f"No se pudieron guardar los estudiantes: {error}",
                parent=ventana
            )
            return

        messagebox.showinfo(
            "Operación exitosa",
            "Las cantidades de estudiantes se "
            "guardaron correctamente.",
            parent=ventana
        )

        if (
            self.pestanaActiva == "Cursos"
            and self.carreraSeleccionada == carrera
            and self.periodoSeleccionado == periodo
        ):

            self.cargarCursosCarrera()

        ventana.destroy()

    def obtenerResumenEstudiantes(self, curso, paralelo):

        asignaturas = self.obtenerAsignaturasNivel(
            curso["carrera"],
            curso["nivel"]
        )

        if not asignaturas:

            return "—", "Sin asignaturas"

        materias = {
            materia["nombre"].casefold(): materia
            for materia in curso.get("materias", [])
        }

        cantidades = []

        for asignatura in asignaturas:

            nombre = asignatura["nombre"].casefold()

            materia = materias.get(nombre, {})

            cantidad = materia.get(
                "estudiantesPorParalelo",
                {}
            ).get(paralelo)

            if cantidad is not None:

                cantidades.append(cantidad)

        if not cantidades:

            return "—", "Pendiente"

        maximo = max(cantidades)

        if len(cantidades) == len(asignaturas):

            estado = "Completo"

        else:

            estado = "Incompleto"

        return maximo, estado

    def mostrarDocentes(self):

        for elemento in self.panelPestana.winfo_children():

            elemento.destroy()

        self.crearSelectorPeriodo(
            self.panelPestana,
            comandoCambio=self.cambiarPeriodoDocentes
        )

        encabezados = {
            "docente": "Docente",
            "carreras": "Carreras",
            "asignaturas": "Asignaturas",
            "paralelos": "Paralelos"
        }

        self.panelDocentes = PanelRegistros(
            self.panelPestana,
            tituloResumen="DOCENTES REGISTRADOS",
            tituloTabla="Docentes registrados",
            textoRegistrar="+ Registrar docente",
            encabezados=encabezados,
            comandoRegistrar=self.registrarDocente,
            comandoEditar=self.editarDocente,
            nombreEstilo="Docentes",
            comandoAdicional=self.asignarMateriasDocente,
            textoAdicional="Asignar materias"
        )

        self.panelDocentes.pack(
            fill="both",
            expand=True
        )

        self.cargarDocentes()

    def cambiarPeriodoDocentes(self, evento=None):

        self.periodoSeleccionado = self.selectorPeriodo.get()

        self.cargarDocentes()

    def obtenerAsignacionesDocente(
        self,
        nombreDocente,
        periodo
    ):

        if not periodo:

            return []

        datos = GestorEstructuraAcademica.cargarDatos()

        asignaciones = []

        for curso in datos:

            if curso.get("periodo") != periodo:

                continue

            for materia in curso.get("materias", []):

                docentes = materia.get(
                    "docentesPorParalelo",
                    {}
                )

                for paralelo, docente in docentes.items():

                    if paralelo not in curso.get("paralelos", []):

                        continue

                    if (
                        str(docente).casefold()
                        != nombreDocente.casefold()
                    ):

                        continue

                    asignaciones.append({
                        "carrera": curso["carrera"],
                        "nivel": str(curso["nivel"]),
                        "asignatura": materia["nombre"],
                        "paralelo": paralelo
                    })

        return asignaciones

    def cargarDocentes(self):

        GestorAcademico.asegurarCargado()

        docentes = sorted(
            GestorAcademico.docentes.values(),
            key=lambda docente: docente.nombre.casefold()
        )

        registros = []

        for docente in docentes:

            asignaciones = self.obtenerAsignacionesDocente(
                docente.nombre,
                self.periodoSeleccionado
            )

            carreras = {
                asignacion["carrera"]
                for asignacion in asignaciones
            }

            asignaturas = {
                (
                    asignacion["carrera"],
                    asignacion["nivel"],
                    asignacion["asignatura"]
                )
                for asignacion in asignaciones
            }

            paralelos = {
                (
                    asignacion["carrera"],
                    asignacion["nivel"],
                    asignacion["paralelo"]
                )
                for asignacion in asignaciones
            }

            registros.append(
                (
                    docente.nombre,
                    len(carreras),
                    len(asignaturas),
                    len(paralelos)
                )
            )

        self.panelDocentes.cargarRegistros(
            registros
        )

    def registrarDocente(self, docente=None):

        editando = docente is not None

        ventana = FormularioBase(
            self.contenedor,
            titulo=(
                "Editar docente"
                if editando
                else "Registrar docente"
            ),
            descripcion=(
                "Modifica la información del docente."
                if editando
                else "Completa la información del nuevo docente."
            ),
            ancho=500,
            alto=350
        )

        formulario = ventana.formulario

        entradaNombre = ventana.crearCampo(
            formulario,
            "Nombre completo del docente"
        )

        if editando:

            entradaNombre.insert(
                0,
                docente.nombre
            )

        tk.Label(
            formulario,
            text=(
                "Las carreras, asignaturas y paralelos "
                "se gestionan mediante la opción "
                "Asignar materias."
            ),
            bg=self.verdeSuave,
            fg=self.texto,
            font=("Segoe UI", 10),
            wraplength=400,
            justify="left",
            padx=12,
            pady=12
        ).pack(
            fill="x",
            pady=10
        )

        ventana.crearBotones(
            textoGuardar=(
                "Guardar cambios"
                if editando
                else "Guardar docente"
            ),
            comandoGuardar=lambda: self.guardarDocente(
                ventana,
                entradaNombre.get(),
                docente
            )
        )

        ventana.mostrar(entradaNombre)

    def guardarDocente(self, ventana, nombre):

        nombre = " ".join(nombre.split())

        if not nombre:

            messagebox.showwarning(
                "Advertencia",
                "Ingrese el nombre del docente.",
                parent=ventana
            )

            return

        if not any(
            caracter.isalpha()
            for caracter in nombre
        ) or any(
            not (
                caracter.isalpha()
                or caracter in " .-'"
            )
            for caracter in nombre
        ):

            messagebox.showwarning(
                "Advertencia",
                "Ingrese un nombre válido.",
                parent=ventana
            )

            return

        GestorAcademico.asegurarCargado()

        if GestorAcademico.buscarDocente(nombre):

            messagebox.showwarning(
                "Docente existente",
                "Ya existe un docente con ese nombre.",
                parent=ventana
            )

            return

        nuevoDocente = Docente(nombre)

        GestorAcademico.docentes[nombre] = nuevoDocente

        try:

            GestorAcademico.guardarDocentes()

        except OSError as error:

            GestorAcademico.docentes.pop(
                nombre,
                None
            )

            messagebox.showerror(
                "Error",
                f"No se pudo guardar el docente: {error}",
                parent=ventana
            )

            return

        if self.pestanaActiva == "Docentes":

            self.cargarDocentes()

        messagebox.showinfo(
            "Operación exitosa",
            "El docente se registró correctamente.",
            parent=ventana
        )

        ventana.destroy()

    def editarDocente(self):

        seleccion = self.panelDocentes.obtenerSeleccion()

        if not seleccion:

            messagebox.showwarning(
                "Seleccionar docente",
                "Selecciona un docente de la tabla.",
                parent=self.contenedor.winfo_toplevel()
            )

            return

        nombre = str(seleccion[0])

        docente = GestorAcademico.buscarDocente(nombre)

        if docente is None:

            messagebox.showwarning(
                "Advertencia",
                "No se encontró el docente seleccionado."
            )

            self.cargarDocentes()

            return

        self.registrarDocente(docente)

    def guardarDocente(self, ventana, nombre, docente=None):

        nombre = " ".join(nombre.split())

        if not nombre:

            messagebox.showwarning(
                "Advertencia",
                "Ingrese el nombre del docente.",
                parent=ventana
            )

            return

        if not any(
            caracter.isalpha()
            for caracter in nombre
        ) or any(
            not (
                caracter.isalpha()
                or caracter in " .-'"
            )
            for caracter in nombre
        ):

            messagebox.showwarning(
                "Advertencia",
                "Ingrese un nombre válido.",
                parent=ventana
            )

            return

        GestorAcademico.asegurarCargado()

        existente = GestorAcademico.buscarDocente(nombre)

        if existente is not None and existente is not docente:

            messagebox.showwarning(
                "Docente existente",
                "Ya existe un docente con ese nombre.",
                parent=ventana
            )

            return

        docentes = GestorAcademico.docentes

        editando = docente is not None

        if editando:

            nombreAnterior = docente.nombre

            if nombreAnterior == nombre:

                messagebox.showinfo(
                    "Información",
                    "No se realizaron cambios.",
                    parent=ventana
                )

                return

            if self.docenteTieneAsignaciones(nombreAnterior):

                messagebox.showwarning(
                    "Docente con asignaciones",
                    "No se puede modificar el nombre porque "
                    "el docente tiene asignaciones u horarios "
                    "registrados.",
                    parent=ventana
                )

                return

            docentes.pop(nombreAnterior, None)

            docente.nombre = nombre

            docentes[nombre] = docente

        else:

            docentes[nombre] = Docente(nombre)

        try:

            GestorAcademico.guardarDocentes()

        except OSError as error:

            docentes.pop(nombre, None)

            if editando:

                docente.nombre = nombreAnterior

                docentes[nombreAnterior] = docente

            messagebox.showerror(
                "Error",
                f"No se pudo guardar el docente: {error}",
                parent=ventana
            )

            return

        Eventos.notificar("Crear Docente", f"Docente: {nombre}")

        if self.pestanaActiva == "Docentes":

            self.cargarDocentes()

        messagebox.showinfo(
            "Operación exitosa",
            (
                "El docente se actualizó correctamente."
                if editando
                else "El docente se registró correctamente."
            ),
            parent=ventana
        )

        ventana.destroy()

    def docenteTieneAsignaciones(self, nombre):

        objetivo = nombre.casefold()

        datos = GestorEstructuraAcademica.cargarDatos()

        for curso in datos:

            for materia in curso.get("materias", []):

                docentes = materia.get(
                    "docentesPorParalelo",
                    {}
                )

                if any(
                    str(docente).casefold() == objetivo
                    for docente in docentes.values()
                ):

                    return True

                if str(
                    materia.get("docente", "")
                ).casefold() == objetivo:

                    return True

        horarios = GestorAcademico._leer_json(
            GestorHorario.RUTA_ARCHIVO,
            {}
        )

        for coordinador in horarios.values():

            for lista in coordinador.get(
                "horarios", {}
            ).values():

                for horario in lista:

                    if str(
                        horario.get("docente", "")
                    ).casefold() == objetivo:

                        return True

            for horario in coordinador.get("eliminados", []):

                if str(
                    horario.get("docente", "")
                ).casefold() == objetivo:

                    return True

        return False

    def asignarMateriasDocente(self):

        seleccion = self.panelDocentes.obtenerSeleccion()

        if not seleccion:
            messagebox.showwarning(
                "Advertencia",
                "Selecciona un docente de la tabla."
            )
            return

        nombreDocente = str(seleccion[0])

        GestorAcademico.asegurarCargado()

        periodos = sorted(
            GestorAcademico.periodos.keys(),
            reverse=True
        )

        if not periodos:
            messagebox.showwarning(
                "Advertencia",
                "Primero debe registrar un período académico."
            )
            return

        ventana = FormularioBase(
            self.contenedor,
            titulo="Asignar materias",
            descripcion="Configura la carga académica del docente.",
            ancho=900,
            alto=780
        )

        ventana.transient("")
        ventana.resizable(True, True)
        ventana.minsize(800, 600)

        formulario = ventana.formulario

        filaSuperior = tk.Frame(
            formulario,
            bg=self.blanco
        )

        filaSuperior.pack(fill="x")

        filaSuperior.columnconfigure(0, weight=1, uniform="datos")
        filaSuperior.columnconfigure(1, weight=1, uniform="datos")

        marcoDocente = tk.Frame(filaSuperior, bg=self.blanco)
        marcoPeriodo = tk.Frame(filaSuperior, bg=self.blanco)

        marcoDocente.grid(
            row=0, column=0,
            sticky="ew", padx=(0, 8)
        )

        marcoPeriodo.grid(
            row=0, column=1,
            sticky="ew", padx=(8, 0)
        )

        entradaDocente = ventana.crearCampo(
            marcoDocente,
            "Docente"
        )

        entradaDocente.insert(0, nombreDocente)
        entradaDocente.config(state="readonly")

        entradaPeriodo = self.crearSelectorAsignacion(
            marcoPeriodo,
            "Período académico",
            periodos
        )

        if self.periodoSeleccionado in periodos:
            entradaPeriodo.set(self.periodoSeleccionado)
        else:
            entradaPeriodo.current(0)

        ttk.Separator(
            formulario,
            orient="horizontal"
        ).pack(fill="x", pady=(0, 10))

        filaAcademica = tk.Frame(
            formulario,
            bg=self.blanco
        )

        filaAcademica.pack(fill="x")

        filaAcademica.columnconfigure(0, weight=1, uniform="academico")
        filaAcademica.columnconfigure(1, weight=1, uniform="academico")

        marcoCarrera = tk.Frame(filaAcademica, bg=self.blanco)
        marcoAsignatura = tk.Frame(filaAcademica, bg=self.blanco)

        marcoCarrera.grid(
            row=0, column=0,
            sticky="ew", padx=(0, 8)
        )

        marcoAsignatura.grid(
            row=0, column=1,
            sticky="ew", padx=(8, 0)
        )

        entradaCarrera = self.crearSelectorAsignacion(
            marcoCarrera,
            "Carrera"
        )

        entradaAsignatura = self.crearSelectorAsignacion(
            marcoAsignatura,
            "Asignatura"
        )

        etiquetaNivel = tk.Label(
            formulario,
            text="Nivel: —",
            bg=self.verdeSuave,
            fg=self.texto,
            font=("Segoe UI", 11, "bold"),
            pady=6
        )

        etiquetaNivel.pack(fill="x", pady=(0, 10))

        tk.Label(
            formulario,
            text="Paralelos disponibles",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")

        contenedorParalelos = tk.Frame(
            formulario,
            bg=self.blanco
        )

        contenedorParalelos.pack(fill="x", pady=5)

        variablesParalelos = {}
        asignaturasDisponibles = []

        asignaciones = []

        for periodo in periodos:

            for asignacion in self.obtenerAsignacionesDocente(
                nombreDocente,
                periodo
            ):

                asignaciones.append({
                    **asignacion,
                    "periodo": periodo
                })

        asignacionesOriginales = [
            asignacion.copy()
            for asignacion in asignaciones
        ]

        def claveAsignacion(asignacion):

            return (
                asignacion["periodo"],
                asignacion["carrera"].casefold(),
                str(asignacion["nivel"]),
                asignacion["asignatura"].casefold(),
                asignacion["paralelo"]
            )

        barraAgregar = tk.Frame(
            formulario,
            bg=self.blanco
        )

        barraAgregar.pack(fill="x", pady=(0, 8))

        ttk.Separator(
            formulario,
            orient="horizontal"
        ).pack(fill="x", pady=5)

        etiquetaTabla = tk.Label(
            formulario,
            text="Asignaciones del docente",
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 12, "bold")
        )

        etiquetaTabla.pack(anchor="w", pady=5)

        encabezados = {
            "carrera": "Carrera",
            "asignatura": "Asignatura",
            "nivel": "Nivel",
            "paralelo": "Paralelo"
        }

        tablaAsignaciones = TablaRegistros(
            formulario,
            encabezados=encabezados,
            colorFondo=self.blanco,
            colorTexto=self.texto,
            colorSeleccion=self.verdeSuave,
            nombreEstilo="AsignacionesDocente"
        )

        tablaAsignaciones.tabla.configure(height=5)

        tablaAsignaciones.pack(
            fill="both",
            expand=True,
            pady=5
        )

        tablaAsignaciones.tabla.column(
            "carrera",
            width=200,
            minwidth=120,
            stretch=True
        )

        tablaAsignaciones.tabla.column(
            "asignatura",
            width=260,
            minwidth=180,
            stretch=True
        )

        tablaAsignaciones.tabla.column(
            "nivel",
            width=70,
            minwidth=60,
            stretch=False
        )

        tablaAsignaciones.tabla.column(
            "paralelo",
            width=80,
            minwidth=70,
            stretch=False
        )

        barraInferior = tk.Frame(
            formulario,
            bg=self.blanco
        )

        barraInferior.pack(side="bottom", fill="x", pady=5, before=tablaAsignaciones)

        etiquetaCantidad = tk.Label(
            barraInferior,
            text="Total: 0 asignaciones",
            bg=self.blanco,
            fg=self.textoSecundario,
            font=("Segoe UI", 10)
        )

        etiquetaCantidad.pack(side="left")

        def actualizarTabla():

            tablaAsignaciones.limpiar()

            periodo = entradaPeriodo.get()

            registros = [
                asignacion
                for asignacion in asignaciones
                if asignacion["periodo"] == periodo
            ]

            registros.sort(
                key=lambda asignacion: (
                    asignacion["carrera"].casefold(),
                    int(asignacion["nivel"]),
                    asignacion["asignatura"].casefold(),
                    asignacion["paralelo"]
                )
            )

            for asignacion in registros:

                tablaAsignaciones.agregarFila((
                    asignacion["carrera"],
                    asignacion["asignatura"],
                    asignacion["nivel"],
                    asignacion["paralelo"]
                ))

            etiquetaTabla.config(
                text=f"Asignaciones del período {periodo}"
            )

            etiquetaCantidad.config(
                text=f"Total: {len(registros)} asignaciones"
            )

        def actualizarParalelos(evento=None):

            for componente in contenedorParalelos.winfo_children():
                componente.destroy()

            variablesParalelos.clear()

            indice = entradaAsignatura.current()

            if indice < 0:

                etiquetaNivel.config(text="Nivel: —")

                return

            asignatura = asignaturasDisponibles[indice]

            nivel = str(asignatura["nivel"])

            etiquetaNivel.config(text=f"Nivel: {nivel}")

            paralelos = self.obtenerParalelosDisponibles(
                entradaCarrera.get(),
                nivel,
                entradaPeriodo.get()
            )

            self.crearOpcionesParalelos(
                contenedorParalelos,
                variablesParalelos,
                paralelos,
                nombreDocente,
                entradaCarrera.get(),
                nivel,
                asignatura["nombre"],
                entradaPeriodo.get(),
                asignaciones
            )

        def actualizarAsignaturas(evento=None):

            asignaturasDisponibles.clear()

            asignaturasDisponibles.extend(
                self.obtenerAsignaturasDisponibles(
                    entradaCarrera.get(),
                    entradaPeriodo.get()
                )
            )

            opciones = [
                f'{asignatura["nombre"]} - Nivel {asignatura["nivel"]}'
                for asignatura in asignaturasDisponibles
            ]

            entradaAsignatura.config(values=opciones)
            entradaAsignatura.set("")

            if opciones:
                entradaAsignatura.current(0)

            actualizarParalelos()

        def actualizarCarreras(evento=None):

            carreras = self.obtenerCarrerasDisponibles(
                entradaPeriodo.get()
            )

            entradaCarrera.config(values=carreras)
            entradaCarrera.set("")

            if carreras:
                entradaCarrera.current(0)

            actualizarAsignaturas()
            actualizarTabla()

        def agregarAsignacion():

            indice = entradaAsignatura.current()

            if indice < 0:

                messagebox.showwarning(
                    "Advertencia",
                    "Selecciona una asignatura.",
                    parent=ventana
                )

                return

            paralelos = [
                paralelo
                for paralelo, variable in variablesParalelos.items()
                if variable.get()
            ]

            if not paralelos:

                messagebox.showwarning(
                    "Advertencia",
                    "Selecciona al menos un paralelo.",
                    parent=ventana
                )

                return

            asignatura = asignaturasDisponibles[indice]

            clavesExistentes = {
                claveAsignacion(registro)
                for registro in asignaciones
            }

            for paralelo in paralelos:

                nuevaAsignacion = {
                    "periodo": entradaPeriodo.get(),
                    "carrera": entradaCarrera.get(),
                    "nivel": str(asignatura["nivel"]),
                    "asignatura": asignatura["nombre"],
                    "paralelo": paralelo
                }

                clave = claveAsignacion(nuevaAsignacion)

                if clave not in clavesExistentes:

                    asignaciones.append(nuevaAsignacion)
                    clavesExistentes.add(clave)

            actualizarTabla()
            actualizarParalelos()

        def retirarAsignacion():

            seleccion = tablaAsignaciones.obtenerSeleccion()

            if not seleccion:

                messagebox.showwarning(
                    "Advertencia",
                    "Selecciona una asignación de la tabla.",
                    parent=ventana
                )

                return

            clave = (
                entradaPeriodo.get(),
                str(seleccion[0]).casefold(),
                str(seleccion[2]),
                str(seleccion[1]).casefold(),
                str(seleccion[3])
            )

            asignaciones[:] = [
                asignacion
                for asignacion in asignaciones
                if claveAsignacion(asignacion) != clave
            ]

            actualizarTabla()
            actualizarParalelos()

        botonAgregar = BotonRedondeado(
            barraAgregar,
            texto="+ Agregar asignación",
            comando=agregarAsignacion,
            colorFondo=self.verdeClaro,
            colorHover=self.verdeOscuro,
            colorTexto=self.blanco,
            alineacion="center",
            alto=36
        )

        botonAgregar.configure(width=190)
        botonAgregar.pack(side="right")

        botonRetirar = BotonRedondeado(
            barraInferior,
            texto="Retirar asignación",
            comando=retirarAsignacion,
            colorFondo=self.verdeSuave,
            colorHover=self.borde,
            colorTexto=self.texto,
            alineacion="center",
            alto=34
        )

        botonRetirar.configure(width=170)
        botonRetirar.pack(side="right")

        entradaPeriodo.bind(
            "<<ComboboxSelected>>",
            actualizarCarreras
        )

        entradaCarrera.bind(
            "<<ComboboxSelected>>",
            actualizarAsignaturas
        )

        entradaAsignatura.bind(
            "<<ComboboxSelected>>",
            actualizarParalelos
        )

        ventana.crearBotones(
            textoGuardar="Guardar asignaciones",
            comandoGuardar=lambda: self.guardarAsignacionesDocente(
                ventana,
                nombreDocente,
                asignaciones,
                asignacionesOriginales
            )
        )

        actualizarCarreras()

        ventana.mostrar(entradaPeriodo)

    def obtenerCarrerasDisponibles(self, periodo):

        cursos = self.obtenerCursosPeriodo(
            periodo=periodo
        )

        carreras = {
            curso["carrera"]
            for curso in cursos
            if curso.get("paralelos")
        }

        return sorted(
            carreras,
            key=str.casefold
        )

    def obtenerAsignaturasDisponibles(self, carrera, periodo):

        carreras = GestorAcademico.cargarCarreras()

        datosCarrera = carreras.get(carrera, {})

        asignaturas = datosCarrera.get(
            "asignaturas",
            []
        )

        cursos = self.obtenerCursosPeriodo(
            carrera=carrera,
            periodo=periodo
        )

        nivelesDisponibles = {
            str(curso["nivel"])
            for curso in cursos
            if curso.get("paralelos")
        }

        return sorted(
            [
                asignatura
                for asignatura in asignaturas
                if str(asignatura["nivel"])
                in nivelesDisponibles
            ],
            key=lambda asignatura: (
                int(asignatura["nivel"]),
                asignatura["nombre"].casefold()
            )
        )

    def obtenerParalelosDisponibles(
        self,
        carrera,
        nivel,
        periodo
    ):

        cursos = self.obtenerCursosPeriodo(
            carrera=carrera,
            periodo=periodo
        )

        for curso in cursos:

            if str(curso["nivel"]) == str(nivel):

                return sorted(
                    curso.get("paralelos", [])
                )

        return []

    def obtenerDocenteAsignado(
        self,
        carrera,
        nivel,
        asignatura,
        paralelo,
        periodo
    ):

        cursos = self.obtenerCursosPeriodo(
            carrera=carrera,
            periodo=periodo
        )

        for curso in cursos:

            if str(curso["nivel"]) != str(nivel):

                continue

            for materia in curso.get("materias", []):

                if (
                    materia["nombre"].casefold()
                    == asignatura.casefold()
                ):

                    return materia.get(
                        "docentesPorParalelo",
                        {}
                    ).get(paralelo)

        return None

    def crearSelectorAsignacion(
        self,
        contenedor,
        titulo,
        opciones=None
    ):

        tk.Label(
            contenedor,
            text=titulo,
            bg=self.blanco,
            fg=self.texto,
            font=("Segoe UI", 11, "bold")
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        selector = ttk.Combobox(
            contenedor,
            values=opciones or [],
            state="readonly",
            font=("Segoe UI", 11)
        )

        selector.pack(
            fill="x",
            ipady=3,
            pady=(0, 5)
        )

        selector.bind(
            "<MouseWheel>",
            lambda evento: "break"
        )

        return selector

    def crearOpcionesParalelos(
        self,
        contenedor,
        variables,
        paralelos,
        nombreDocente,
        carrera,
        nivel,
        asignatura,
        periodo,
        asignaciones
    ):

        for columna in range(4):

            contenedor.columnconfigure(
                columna,
                weight=1,
                uniform="paralelosDocente"
            )

        for indice, paralelo in enumerate(paralelos):

            docenteAsignado = self.obtenerDocenteAsignado(
                carrera,
                nivel,
                asignatura,
                paralelo,
                periodo
            )

            agregado = any(
                registro["periodo"] == periodo
                and registro["carrera"].casefold() == carrera.casefold()
                and str(registro["nivel"]) == str(nivel)
                and registro["asignatura"].casefold() == asignatura.casefold()
                and registro["paralelo"] == paralelo
                for registro in asignaciones
            )

            ocupado = (
                bool(docenteAsignado)
                and docenteAsignado.casefold()
                != nombreDocente.casefold()
            )

            variable = tk.BooleanVar(
                master=contenedor,
                value=False
            )

            variables[paralelo] = variable

            color = (
                self.fondo
                if ocupado
                else self.verdeSuave
            )

            tarjeta = tk.Frame(
                contenedor,
                bg=color
            )

            tarjeta.grid(
                row=indice // 4,
                column=indice % 4,
                sticky="nsew",
                padx=4,
                pady=4
            )

            opcion = tk.Checkbutton(
                tarjeta,
                text=f"Paralelo {paralelo}",
                variable=variable,
                bg=color,
                fg=self.texto,
                activebackground=color,
                selectcolor=self.blanco,
                font=("Segoe UI", 10, "bold")
            )

            opcion.pack(pady=(2, 0))

            if ocupado:

                opcion.config(state="disabled")

                estado = "Ocupado"

            elif agregado:

                opcion.config(state="disabled")

                estado = "Agregado"

            else:

                estado = "Disponible"

            tk.Label(
                tarjeta,
                text=estado,
                bg=color,
                fg=self.textoSecundario,
                font=("Segoe UI", 9)
            ).pack(pady=(0, 5))

    def guardarAsignacionesDocente(
        self,
        ventana,
        nombreDocente,
        asignaciones,
        asignacionesOriginales
    ):

        GestorAcademico.asegurarCargado()

        if GestorAcademico.buscarDocente(nombreDocente) is None:

            messagebox.showwarning(
                "Advertencia",
                "El docente ya no se encuentra registrado.",
                parent=ventana
            )

            return

        datos = GestorEstructuraAcademica.cargarDatos()

        carreras = GestorAcademico.cargarCarreras()

        def clave(asignacion):

            return (
                asignacion["periodo"],
                asignacion["carrera"].casefold(),
                str(asignacion["nivel"]),
                asignacion["asignatura"].casefold(),
                asignacion["paralelo"]
            )

        originales = {
            clave(asignacion): asignacion
            for asignacion in asignacionesOriginales
        }

        actuales = {
            clave(asignacion): asignacion
            for asignacion in asignaciones
        }

        nuevas = [
            asignacion
            for identificador, asignacion in actuales.items()
            if identificador not in originales
        ]

        retiradas = [
            asignacion
            for identificador, asignacion in originales.items()
            if identificador not in actuales
        ]

        if not nuevas and not retiradas:

            messagebox.showinfo(
                "Información",
                "No se realizaron cambios.",
                parent=ventana
            )

            return

        def buscarCurso(asignacion):

            return next(
                (
                    curso
                    for curso in datos
                    if curso.get("periodo") == asignacion["periodo"]
                    and curso.get("carrera", "").casefold()
                    == asignacion["carrera"].casefold()
                    and str(curso.get("nivel"))
                    == str(asignacion["nivel"])
                ),
                None
            )

        def buscarMateria(curso, nombre):

            return next(
                (
                    materia
                    for materia in curso.get("materias", [])
                    if materia["nombre"].casefold()
                    == nombre.casefold()
                ),
                None
            )

        for asignacion in nuevas:

            curso = buscarCurso(asignacion)

            paralelo = asignacion["paralelo"]

            if (
                asignacion["periodo"] not in GestorAcademico.periodos
                or curso is None
                or paralelo not in curso.get("paralelos", [])
            ):

                messagebox.showwarning(
                    "Advertencia",
                    "Uno de los cursos o paralelos ya no está disponible.",
                    parent=ventana
                )

                return

            materiasCarrera = carreras.get(
                asignacion["carrera"], {}
            ).get("asignaturas", [])

            existeMateria = any(
                materia["nombre"].casefold()
                == asignacion["asignatura"].casefold()
                and str(materia["nivel"])
                == str(asignacion["nivel"])
                for materia in materiasCarrera
            )

            if not existeMateria:

                messagebox.showwarning(
                    "Advertencia",
                    "Una de las asignaturas ya no está registrada.",
                    parent=ventana
                )

                return

            materia = buscarMateria(
                curso,
                asignacion["asignatura"]
            )

            if materia is not None:

                docenteActual = materia.get(
                    "docentesPorParalelo", {}
                ).get(paralelo)

                if (
                    docenteActual
                    and docenteActual.casefold()
                    != nombreDocente.casefold()
                ):

                    messagebox.showwarning(
                        "Paralelo ocupado",
                        f'{asignacion["asignatura"]} - '
                        f'Paralelo {paralelo} '
                        f'ya tiene otro docente asignado.',
                        parent=ventana
                    )

                    return

        for asignacion in retiradas:

            curso = buscarCurso(asignacion)

            if curso is None:
                continue

            materia = buscarMateria(
                curso,
                asignacion["asignatura"]
            )

            if materia is None:
                continue

            docentes = materia.get(
                "docentesPorParalelo", {}
            )

            paralelo = asignacion["paralelo"]

            docenteActual = docentes.get(paralelo, "")

            if docenteActual.casefold() == nombreDocente.casefold():

                docentes.pop(paralelo, None)

        for asignacion in nuevas:

            curso = buscarCurso(asignacion)

            materia = buscarMateria(
                curso,
                asignacion["asignatura"]
            )

            if materia is None:

                materia = {
                    "nombre": asignacion["asignatura"],
                    "estudiantesPorParalelo": {},
                    "docentesPorParalelo": {}
                }

                curso.setdefault(
                    "materias", []
                ).append(materia)

            docentes = materia.setdefault(
                "docentesPorParalelo", {}
            )

            docentes[asignacion["paralelo"]] = nombreDocente

        try:

            GestorEstructuraAcademica.guardarDatos(datos)

        except OSError as error:

            messagebox.showerror(
                "Error",
                f"No se pudieron guardar las asignaciones: {error}",
                parent=ventana
            )

            return

        if self.pestanaActiva == "Docentes":

            self.cargarDocentes()

        messagebox.showinfo(
            "Operación exitosa",
            "Las asignaciones se guardaron correctamente.",
            parent=ventana
        )

        ventana.destroy()