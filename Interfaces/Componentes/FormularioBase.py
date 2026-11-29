import tkinter as tk

from .BotonRedondeado import BotonRedondeado


class FormularioBase(tk.Toplevel):

    def __init__(
        self,
        contenedor,
        titulo,
        descripcion="",
        ancho=500,
        alto=480
    ):

        super().__init__(contenedor)

        self.verdeOscuro = "#123D40"
        self.verdeClaro = "#25877D"
        self.verdeSuave = "#DDF1EB"
        self.fondo = "#F4F8F7"
        self.blanco = "#FFFFFF"
        self.texto = "#123D40"
        self.textoSecundario = "#475569"
        self.borde = "#D4E4E0"

        self.title(titulo)
        self.resizable(False, False)
        self.configure(bg=self.blanco)

        principal = contenedor.winfo_toplevel()

        self.transient(principal)

        principal.update_idletasks()

        x = principal.winfo_rootx() + (
            principal.winfo_width() - ancho
        ) // 2

        y = principal.winfo_rooty() + (
            principal.winfo_height() - alto
        ) // 2

        self.geometry(
            f"{ancho}x{alto}+{max(0, x)}+{max(0, y)}"
        )

        self.crearEncabezado(titulo)
        self.crearContenedores(descripcion, ancho)

    def crearEncabezado(self, titulo):

        encabezado = tk.Frame(
            self,
            bg=self.verdeOscuro
        )

        encabezado.pack(fill="x")

        tk.Label(
            encabezado,
            text=titulo,
            font=("Segoe UI", 18, "bold"),
            bg=self.verdeOscuro,
            fg=self.blanco
        ).pack(
            anchor="w",
            padx=20,
            pady=15
        )

    def crearContenedores(self, descripcion, ancho):

        self.botones = tk.Frame(
            self,
            bg=self.blanco
        )

        self.botones.pack(
            side="bottom",
            fill="x",
            padx=20,
            pady=15
        )

        self.formulario = tk.Frame(
            self,
            bg=self.blanco
        )

        self.formulario.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        if descripcion:

            tk.Label(
                self.formulario,
                text=descripcion,
                font=("Segoe UI", 10),
                bg=self.blanco,
                fg=self.textoSecundario,
                wraplength=ancho - 40,
                justify="left"
            ).pack(
                anchor="w",
                pady=(0, 15)
            )

    def crearCampo(self, contenedor, titulo):

        tk.Label(
            contenedor,
            text=titulo,
            font=("Segoe UI", 11, "bold"),
            bg=self.blanco,
            fg=self.texto
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        entrada = tk.Entry(
            contenedor,
            font=("Segoe UI", 11),
            bg=self.fondo,
            fg=self.texto,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.borde,
            highlightcolor=self.verdeClaro
        )

        entrada.pack(
            fill="x",
            ipady=7,
            pady=(0, 10)
        )

        return entrada

    def filtrarCampo(self, entrada, permitidos, limite):

        valor = entrada.get()

        valorFiltrado = "".join(
            caracter for caracter in valor
            if caracter in permitidos
        )[:limite]

        if valor != valorFiltrado:

            posicion = entrada.index(tk.INSERT)

            entrada.delete(0, tk.END)
            entrada.insert(0, valorFiltrado)

            entrada.icursor(
                min(posicion, len(valorFiltrado))
            )

    def crearBotones(self, textoGuardar, comandoGuardar):

        botonGuardar = BotonRedondeado(
            self.botones,
            texto=textoGuardar,
            comando=comandoGuardar,
            colorFondo=self.verdeClaro,
            colorHover=self.verdeOscuro,
            colorTexto=self.blanco,
            radio=20,
            alto=38,
            alineacion="center"
        )

        botonGuardar.configure(width=160)
        botonGuardar.pack(side="right")

        botonCancelar = BotonRedondeado(
            self.botones,
            texto="Cancelar",
            comando=self.destroy,
            colorFondo=self.fondo,
            colorHover=self.verdeSuave,
            colorTexto=self.texto,
            colorBorde=self.borde,
            radio=20,
            alto=38,
            alineacion="center"
        )

        botonCancelar.configure(width=110)

        botonCancelar.pack(
            side="right",
            padx=10
        )

    def mostrar(self, campoInicial=None):

        self.update_idletasks()
        self.lift()
        self.focus_force()

        if campoInicial is not None:

            self.after(
                150,
                campoInicial.focus_force
            )