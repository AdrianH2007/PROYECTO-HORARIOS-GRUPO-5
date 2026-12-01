import tkinter as tk

from .BotonRedondeado import BotonRedondeado
from .TablaRegistros import TablaRegistros


class PanelRegistros(tk.Frame):

    def __init__(
        self,
        contenedor,
        tituloResumen,
        tituloTabla,
        textoRegistrar,
        encabezados,
        comandoRegistrar,
        comandoEditar=None,
        nombreEstilo="Registros",
        textoEditar="Editar",
        comandoAdicional=None,
        textoAdicional=""
    ):

        self.verdeOscuro = "#123D40"
        self.verdeClaro = "#25877D"
        self.verdeSuave = "#DDF1EB"
        self.fondo = "#F4F8F7"
        self.blanco = "#FFFFFF"
        self.texto = "#123D40"
        self.borde = "#D4E4E0"

        super().__init__(
            contenedor,
            bg=self.fondo
        )

        self.crearResumen(tituloResumen)

        self.crearPanel(
            tituloTabla,
            textoRegistrar,
            comandoRegistrar,
            comandoEditar,
            textoEditar,
            comandoAdicional,
            textoAdicional
        )

        self.crearTabla(
            encabezados,
            nombreEstilo
        )

    def crearResumen(self, titulo):

        resumen = tk.Frame(
            self,
            bg=self.verdeSuave
        )

        resumen.pack(
            fill="x",
            pady=(0, 20)
        )

        tk.Label(
            resumen,
            text=titulo,
            font=("Segoe UI", 10),
            bg=self.verdeSuave,
            fg=self.verdeClaro
        ).pack(
            anchor="w",
            padx=20,
            pady=(12, 0)
        )

        self.cantidad = tk.Label(
            resumen,
            text="—",
            font=("Segoe UI", 24, "bold"),
            bg=self.verdeSuave,
            fg=self.texto
        )

        self.cantidad.pack(
            anchor="w",
            padx=20,
            pady=(0, 12)
        )

    def crearPanel(
        self,
        tituloTabla,
        textoRegistrar,
        comandoRegistrar,
        comandoEditar,
        textoEditar="Editar",
        comandoAdicional=None,
        textoAdicional=""
    ):

        self.panel = tk.Frame(
            self,
            bg=self.blanco,
            highlightbackground=self.borde,
            highlightthickness=1
        )

        self.panel.pack(
            fill="both",
            expand=True
        )

        encabezado = tk.Frame(
            self.panel,
            bg=self.blanco
        )

        encabezado.pack(
            fill="x",
            padx=15,
            pady=15
        )

        tk.Label(
            encabezado,
            text=tituloTabla,
            font=("Segoe UI", 16, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(side="left")

        if textoRegistrar is not None and comandoRegistrar is not None:

            self.crearBotonAccion(
                encabezado,
                texto=textoRegistrar,
                comando=comandoRegistrar,
                ancho=180,
                principal=True
            )

        if comandoEditar is not None:

            self.crearBotonAccion(
                encabezado,
                texto=textoEditar,
                comando=comandoEditar,
                ancho=100
            )

        if comandoAdicional is not None:

            self.crearBotonAccion(
                encabezado,
                texto=textoAdicional,
                comando=comandoAdicional,
                ancho=120
            )

    def crearBotonAccion(
        self,
        contenedor,
        texto,
        comando,
        ancho,
        principal=False
    ):

        boton = BotonRedondeado(
            contenedor,
            texto=texto,
            comando=comando,
            colorFondo=(
                self.verdeClaro
                if principal
                else self.verdeSuave
            ),
            colorHover=(
                self.verdeOscuro
                if principal
                else self.borde
            ),
            colorTexto=(
                self.blanco
                if principal
                else self.texto
            ),
            radio=20,
            alto=38,
            alineacion="center"
        )

        boton.configure(width=ancho)

        boton.pack(
            side="right",
            padx=(0, 0) if principal else (0, 10)
        )

        return boton

    def crearTabla(self, encabezados, nombreEstilo):

        self.tabla = TablaRegistros(
            self.panel,
            encabezados=encabezados,
            colorFondo=self.blanco,
            colorTexto=self.texto,
            colorSeleccion=self.verdeSuave,
            nombreEstilo=nombreEstilo
        )

        self.tabla.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

    def actualizarCantidad(self, cantidad):

        self.cantidad.config(
            text=str(cantidad)
        )

    def cargarRegistros(self, registros):

        self.tabla.limpiar()

        cantidad = 0

        for registro in registros:

            self.tabla.agregarFila(registro)
            cantidad += 1

        self.actualizarCantidad(cantidad)

    def obtenerSeleccion(self):

        return self.tabla.obtenerSeleccion()