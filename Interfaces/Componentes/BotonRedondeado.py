import tkinter as tk
from .FigurasSuaves import crearFiguraSuave

class BotonRedondeado(tk.Canvas):

    def __init__(
        self,
        contenedor,
        texto,
        comando,
        colorFondo="#123D40",
        colorHover="#25877D",
        colorTexto="#FFFFFF",
        radio=18,
        alto=40,
        alineacion="w",
        colorBorde="",
        mostrarFlecha=False,
        colorFlecha="#25877D",
        icono=""
    ):
        super().__init__(
            contenedor,
            height=alto,
            bg=contenedor.cget("bg"),
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            takefocus=True
        )

        self.texto = texto
        self.comando = comando
        self.colorFondo = colorFondo
        self.colorHover = colorHover
        self.colorTexto = colorTexto
        self.radio = radio
        self.alineacion = alineacion
        self.colorBorde = colorBorde
        self.mostrarFlecha = mostrarFlecha
        self.colorFlecha = colorFlecha
        self.icono = icono

        self.seleccionado = False
        self.cursorDentro = False
        self.imagenFondo = None

        self.bind("<Configure>", self.dibujarBoton)
        self.bind("<Enter>", self.entrarCursor)
        self.bind("<Leave>", self.salirCursor)
        self.bind("<Button-1>", self.ejecutarComando)
        self.bind("<Return>", self.ejecutarComando)
        self.bind("<space>", self.ejecutarComando)
        self.bind("<FocusIn>", self.dibujarBoton)
        self.bind("<FocusOut>", self.dibujarBoton)

    def dibujarBoton(self, evento=None):

        self.delete("all")

        ancho = self.winfo_width()
        alto = self.winfo_height()

        if ancho <= 2 or alto <= 2:
            return

        color = (
            self.colorHover
            if self.seleccionado or self.cursorDentro
            else self.colorFondo
        )

        borde = (
            self.colorTexto
            if self.focus_get() == self
            else self.colorBorde
        )

        self.imagenFondo = crearFiguraSuave(
            ancho=ancho,
            alto=alto,
            radio=self.radio,
            colorFondo=color,
            colorBorde=borde
        )

        self.create_image(
            0, 0,
            image=self.imagenFondo,
            anchor="nw"
        )

        posicionX = (
            15 if self.alineacion == "w"
            else ancho / 2
        )

        if self.icono:

            self.create_text(
                25,
                alto / 2,
                text=self.icono,
                fill=self.colorFlecha,
                font=("Segoe UI Symbol", 16)
            )

            if self.alineacion == "w":
                posicionX = 48

        self.create_text(
            posicionX,
            alto / 2,
            text=self.texto,
            fill=self.colorTexto,
            font=("Segoe UI Semibold", 11),
            anchor=self.alineacion
        )

        if self.mostrarFlecha:

            self.create_text(
                ancho - 22,
                alto / 2,
                text="❯",
                fill=self.colorFlecha,
                font=("Segoe UI Symbol", 12)
            )

    def entrarCursor(self, evento):
        self.cursorDentro = True
        self.dibujarBoton()

    def salirCursor(self, evento):
        self.cursorDentro = False
        self.dibujarBoton()

    def seleccionar(self, estado):
        self.seleccionado = estado
        self.dibujarBoton()

    def ejecutarComando(self, evento=None):
        if self.comando is not None:
            self.comando()