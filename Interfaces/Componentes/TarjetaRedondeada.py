import tkinter as tk
from .FigurasSuaves import crearFiguraSuave


class TarjetaRedondeada(tk.Canvas):

    def __init__(
        self,
        contenedor,
        titulo,
        cantidad,
        icono,
        colorFondo="#FFFFFF",
        colorBorde="#D4E4E0",
        colorPrincipal="#25877D",
        colorSuave="#DDF1EB",
        colorTexto="#475569",
        radio=18,
        alto=105
    ):
        super().__init__(
            contenedor,
            width=1,
            height=alto,
            bg=contenedor.cget("bg"),
            highlightthickness=0,
            bd=0
        )

        self.titulo = titulo
        self.cantidad = cantidad
        self.icono = icono
        self.colorFondo = colorFondo
        self.colorBorde = colorBorde
        self.colorPrincipal = colorPrincipal
        self.colorSuave = colorSuave
        self.colorTexto = colorTexto
        self.radio = radio

        self.imagenFondo = None
        self.imagenIcono = None

        self.bind("<Configure>", self.dibujarTarjeta)

    def dibujarTarjeta(self, evento=None):

        self.delete("all")

        ancho = self.winfo_width()
        alto = self.winfo_height()

        if ancho < 80 or alto < 70:
            return

        self.imagenFondo = crearFiguraSuave(
            ancho=ancho,
            alto=alto,
            radio=self.radio,
            colorFondo=self.colorFondo,
            colorBorde=self.colorBorde
        )

        self.create_image(
            0, 0,
            image=self.imagenFondo,
            anchor="nw"
        )

        self.create_text(
            15, 25,
            text=self.titulo,
            font=("Segoe UI Semibold", 11),
            fill=self.colorTexto,
            anchor="w"
        )

        self.imagenIcono = crearFiguraSuave(
            ancho=37,
            alto=35,
            radio=10,
            colorFondo=self.colorSuave
        )

        self.create_image(
            ancho - 52, 12,
            image=self.imagenIcono,
            anchor="nw"
        )

        self.create_text(
            ancho - 33, 29,
            text=self.icono,
            font=("Segoe UI Symbol", 16),
            fill=self.colorPrincipal
        )

        self.create_text(
            15, 70,
            text=self.cantidad,
            font=("Segoe UI Semibold", 26, "bold"),
            fill=self.colorPrincipal,
            anchor="w"
        )

    def actualizarCantidad(self, cantidad):

        self.cantidad = cantidad
        self.dibujarTarjeta()