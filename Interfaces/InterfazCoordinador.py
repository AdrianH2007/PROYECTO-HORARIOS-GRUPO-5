import tkinter as tk
from tkinter import ttk, messagebox

from Clases.Eventos import Eventos
from Persistencia import GestorAcademico
from .Componentes.BotonRedondeado import BotonRedondeado
from .Componentes.TarjetaRedondeada import TarjetaRedondeada
from .Componentes.FigurasSuaves import crearFiguraSuave
from .InterfazDatosAcademicos import InterfazDatosAcademicos
from .InterfazGenerarHorarios import InterfazGenerarHorarios
from .InterfazVisualizarHorarios import InterfazVisualizarHorarios
from .InterfazModificarHorarios import InterfazModificarHorarios
from .InterfazEliminarHorarios import InterfazEliminarHorarios
from .InterfazRecuperarHorarios import InterfazRecuperarHorarios

class InterfazCoordinador:

    def __init__(self, ventana, coordinador=None):
        self.ventana = ventana
        self.coordinador = coordinador

        self.ventana.title("ClassPlaner - Coordinador Académico")
        self.ventana.geometry("1100x650")
        self.ventana.minsize(900, 550)
        self.ventana.configure(bg="#F1F5F9")

        self.verdeOscuro = "#123D40"
        self.verdeClaro = "#25877D"
        self.verdeSuave = "#DDF1EB"
        self.fondo = "#F4F8F7"
        self.blanco = "#FFFFFF"
        self.texto = "#123D40"
        self.textoSecundario = "#475569"
        self.borde = "#D4E4E0"

        self.ventana.configure(bg=self.fondo)

        self.crearMenuLateral()
        self.crearPanelPrincipal()
        self.mostrarInicio()

    def crearMenuLateral(self):
        self.menuLateral = tk.Frame(
            self.ventana,
            bg=self.verdeOscuro,
            width=250
        )

        self.menuLateral.pack(side="right", fill="y")
        self.menuLateral.pack_propagate(False)

        tk.Label(
            self.menuLateral,
            text="ClassPlaner",
            font=("Segoe UI", 24, "bold"),
            bg=self.verdeOscuro,
            fg=self.blanco
        ).pack(pady=(25, 0))

        tk.Label(
            self.menuLateral,
            text="GESTIÓN DE HORARIOS",
            font=("Segoe UI", 10),
            bg=self.verdeOscuro,
            fg="#B6DAD4"
        ).pack(pady=(0, 25))

        tk.Frame(
            self.menuLateral,
            bg="#54807D",
            height=1
        ).pack(fill="x", padx=20, pady=10)

        opciones = [
            ("⌂", "Inicio", self.mostrarInicio),
            ("▤", "Datos académicos", self.mostrarDatosAcademicos),
            ("⊞", "Generar horarios", self.mostrarGenerarHorarios),
            ("▦", "Visualizar horarios", self.mostrarHorarios),
            ("✎", "Modificar horarios", self.mostrarModificar),
            ("⊖", "Eliminar horarios", self.mostrarEliminar),
            ("↶", "Recuperar horarios", self.mostrarRecuperar)
        ]

        self.botonesMenu = {}
        self.opcionActiva = "Inicio"

        for icono, texto, comando in opciones:
            self.crearBotonMenu(icono, texto, comando)

        BotonRedondeado(
            self.menuLateral,
            texto="↪    Cerrar sesión",
            comando=self.cerrarSesion,
            colorFondo="#205B59",
            colorHover=self.verdeClaro,
            colorTexto=self.blanco,
            radio=18,
            alto=40,
            alineacion="center"
        ).pack(side="bottom", fill="x", padx=15, pady=20)

    def crearBotonMenu(self, icono, texto, comando):

        boton = BotonRedondeado(
            self.menuLateral,
            texto=f"{icono}    {texto}",
            comando=lambda: self.seleccionarOpcion(texto, comando),
            colorFondo=self.verdeOscuro,
            colorHover=self.verdeClaro,
            colorTexto=self.blanco,
            radio=18,
            alto=40,
            alineacion="w"
        )

        boton.pack(fill="x", padx=12, pady=3)

        self.botonesMenu[texto] = boton

        if texto == self.opcionActiva:
            boton.seleccionar(True)

    def crearPanelPrincipal(self):

            self.panelPrincipal = tk.Frame(
                self.ventana,
                bg=self.fondo
            )

            self.panelPrincipal.pack(
                side="left",
                fill="both",
                expand=True
            )

            self.encabezado = tk.Frame(
                self.panelPrincipal,
                bg=self.verdeClaro,
                height=65
            )

            self.encabezado.pack(fill="x")
            self.encabezado.pack_propagate(False)

            self.tituloSeccion = tk.Label(
                self.encabezado,
                text="Panel del coordinador",
                font=("Segoe UI Semibold", 16, "bold"),
                bg=self.verdeClaro,
                fg=self.blanco
            )

            self.tituloSeccion.pack(side="left", padx=25)

            iconoPerfil = tk.Canvas(
                self.encabezado,
                width=42,
                height=42,
                bg=self.verdeClaro,
                highlightthickness=0,
                bd=0
            )

            iconoPerfil.pack(side="right", padx=20)

            self.imagenPerfil = crearFiguraSuave(
                ancho=42,
                alto=42,
                radio=21,
                colorFondo=self.verdeSuave
            )

            iconoPerfil.create_image(
                0, 0,
                image=self.imagenPerfil,
                anchor="nw"
            )

            iconoPerfil.create_text(
                21, 21,
                text="👤",
                font=("Segoe UI Symbol", 17),
                fill=self.verdeClaro
            )

            self.contenido = tk.Frame(
                self.panelPrincipal,
                bg=self.fondo
            )

            self.contenido.pack(
                fill="both",
                expand=True,
                padx=25,
                pady=25
            )

    def seleccionarOpcion(self, texto, comando):

        self.opcionActiva = texto

        for nombre, boton in self.botonesMenu.items():
            boton.seleccionar(nombre == texto)

        comando()

    def limpiarContenido(self):
        for componente in self.contenido.winfo_children():
            componente.destroy()

    def mostrarInicio(self):
        self.limpiarContenido()
        self.tituloSeccion.config(text="Panel del coordinador")

        nombre = "Coordinador"

        if self.coordinador is not None:
            nombre = self.coordinador.usuario

        tk.Label(
            self.contenido,
            text=f"Bienvenido, {nombre}",
            font=("Segoe UI Semibold", 25, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenido,
            text="Administra y organiza los horarios académicos.",
            font=("Segoe UI ", 12),
            bg=self.fondo,
            fg="#475569"
        ).pack(anchor="w", pady=(5, 25))

        contenedorTarjetas = tk.Frame(
            self.contenido,
            bg=self.fondo
        )

        contenedorTarjetas.pack(fill="x")

        totalCarreras, totalAsignaturas, totalHorarios = self.obtenerTotales()

        self.crearTarjeta(contenedorTarjetas, "Carreras", str(totalCarreras))
        self.crearTarjeta(contenedorTarjetas, "Asignaturas", str(totalAsignaturas))
        self.crearTarjeta(contenedorTarjetas, "Horarios", str(totalHorarios))

        tk.Label(
            self.contenido,
            text="Accesos rápidos",
            font=("Segoe UI Semibold", 17, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w", pady=(30, 15))

        self.crearAccesoRapido(
            "Registrar datos académicos",
            self.mostrarDatosAcademicos
        )

        self.crearAccesoRapido(
            "Generar un nuevo horario",
            self.mostrarGenerarHorarios
        )

        self.crearAccesoRapido(
            "Consultar horarios",
            self.mostrarHorarios
        )

    def obtenerTotales(self):
        """Devuelve (carreras, asignaturas, horarios) registrados."""

        carreras = GestorAcademico.cargarCarreras()

        totalAsignaturas = sum(
            len(datos.get("asignaturas", []))
            for datos in carreras.values()
        )

        horarios = set()

        if self.coordinador is not None:

            self.coordinador.gestor.cargarHorarios()

            for lista in self.coordinador.gestor.horarios.values():
                for h in lista:
                    tieneClase = (
                        h.get("estado") != "libre"
                        and (h.get("asignatura") or h.get("materia"))
                    )

                    if tieneClase:
                        horarios.add(self.coordinador.nombreHorarioDe(h))

        return len(carreras), totalAsignaturas, len(horarios)

    def crearTarjeta(self, contenedor, titulo, cantidad):

        iconos = {
            "Carreras": "▤",
            "Asignaturas": "▣",
            "Horarios": "▦"
        }

        tarjeta = TarjetaRedondeada(
            contenedor,
            titulo=titulo,
            cantidad=cantidad,
            icono=iconos.get(titulo, ""),
            colorFondo=self.blanco,
            colorBorde=self.borde,
            colorPrincipal=self.verdeClaro,
            colorSuave=self.verdeSuave,
            colorTexto=self.textoSecundario,
            radio=18,
            alto=105
        )

        tarjeta.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        return tarjeta

    def crearAccesoRapido(self, texto, comando):

        opciones = {
            "Registrar datos académicos": "Datos académicos",
            "Generar un nuevo horario": "Generar horarios",
            "Consultar horarios": "Visualizar horarios"
        }

        iconos = {
            "Registrar datos académicos": "▤",
            "Generar un nuevo horario": "⊞",
            "Consultar horarios": "▦"
        }

        boton = BotonRedondeado(
            self.contenido,
            texto=texto,
            comando=lambda: self.seleccionarOpcion(
                opciones[texto], comando
            ),
            colorFondo=self.blanco,
            colorHover=self.verdeSuave,
            colorTexto=self.texto,
            colorBorde=self.borde,
            mostrarFlecha=True,
            colorFlecha=self.verdeClaro,
            icono=iconos.get(texto, ""),
            radio=18,
            alto=48,
            alineacion="w"
        )

        boton.pack(fill="x", pady=5)

    def mostrarSeccion(self, titulo):
        self.limpiarContenido()
        self.tituloSeccion.config(text=titulo)

        tk.Label(
            self.contenido,
            text=titulo,
            font=("Segoe UI Semibold", 24, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

    def mostrarDatosAcademicos(self):
        self.limpiarContenido()
        self.tituloSeccion.config(text="Datos académicos")
        self.interfazDatosAcademicos = InterfazDatosAcademicos(
            self.contenido,
            self.coordinador
        )

    def mostrarGenerarHorarios(self):
        self.limpiarContenido()
        self.tituloSeccion.config(text="Generar horarios")
        self.interfazGenerarHorarios = InterfazGenerarHorarios(
            self.contenido,
            self.coordinador
        )

    def mostrarHorarios(self):
        self.limpiarContenido()
        self.tituloSeccion.config(text="Visualizar horarios")
        self.interfazVisualizarHorarios = InterfazVisualizarHorarios(
            self.contenido,
            self.coordinador
        )

    def mostrarModificar(self):
        self.limpiarContenido()
        self.tituloSeccion.config(text="Modificar horarios")
        self.interfazModificarHorarios = InterfazModificarHorarios(
            self.contenido,
            self.coordinador
        )

    def mostrarEliminar(self):
        self.limpiarContenido()
        self.tituloSeccion.config(text="Eliminar horarios")
        self.interfazEliminarHorarios = InterfazEliminarHorarios(
            self.contenido,
            self.coordinador
        )

    def mostrarRecuperar(self):
        self.limpiarContenido()
        self.tituloSeccion.config(text="Recuperar horarios")
        self.interfazRecuperarHorarios = InterfazRecuperarHorarios(
            self.contenido,
            self.coordinador
        )

    def cerrarSesion(self):
        respuesta = messagebox.askyesno(
            "Cerrar sesión",
            "¿Estás seguro de que deseas cerrar sesión?"
        )

        if respuesta:
            if self.coordinador is not None:
                self.coordinador.cerrarSesion()
            Eventos.notificar("Cierre de sesión")
            Eventos.limpiarSesion()
            self.ventana.destroy()

if __name__ == "__main__":
    ventana = tk.Tk()
    interfaz = InterfazCoordinador(ventana)
    ventana.mainloop()