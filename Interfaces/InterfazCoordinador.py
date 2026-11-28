import tkinter as tk
from tkinter import ttk, messagebox


class InterfazCoordinador:

    def __init__(self, ventana, coordinador=None):
        self.ventana = ventana
        self.coordinador = coordinador

        self.ventana.title("ClassPlaner - Coordinador Académico")
        self.ventana.geometry("1100x650")
        self.ventana.minsize(900, 550)
        self.ventana.configure(bg="#F1F5F9")

        # Colores de la interfaz
        self.azulOscuro = "#172B46"
        self.azulClaro = "#315D8C"
        self.fondo = "#F1F5F9"
        self.blanco = "#FFFFFF"
        self.texto = "#172B46"

        self.crearMenuLateral()
        self.crearPanelPrincipal()
        self.mostrarInicio()

    def crearMenuLateral(self):
        self.menuLateral = tk.Frame(
            self.ventana,
            bg=self.azulOscuro,
            width=250
        )

        self.menuLateral.pack(side="left", fill="y")
        self.menuLateral.pack_propagate(False)

        tk.Label(
            self.menuLateral,
            text="ClassPlaner",
            font=("Segoe UI", 24, "bold"),
            bg=self.azulOscuro,
            fg=self.blanco
        ).pack(pady=(25, 0))

        tk.Label(
            self.menuLateral,
            text="GESTIÓN DE HORARIOS",
            font=("Segoe UI", 10),
            bg=self.azulOscuro,
            fg="#A9BFD6"
        ).pack(pady=(0, 25))

        ttk.Separator(
            self.menuLateral,
            orient="horizontal"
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

        tk.Button(
            self.menuLateral,
            text="Cerrar sesión",
            command=self.cerrarSesion,
            bg="#3B4D64",
            fg=self.blanco,
            font=("Segoe UI Semibold", 11),
            relief="flat",
            cursor="hand2"
        ).pack(side="bottom", fill="x", padx=15, pady=20)

    def crearBotonMenu(self, icono, texto, comando):

        boton = tk.Button(
            self.menuLateral,
            text=f"{icono}    {texto}",
            command=lambda: self.seleccionarOpcion(texto, comando),
            font=("Segoe UI Semibold", 11),
            bg=self.azulOscuro,
            fg=self.blanco,
            activebackground=self.azulClaro,
            activeforeground=self.blanco,
            relief="flat",
            bd=0,
            anchor="w",
            padx=15,
            pady=8,
            cursor="hand2"
        )

        boton.pack(fill="x", padx=12, pady=3)

        self.botonesMenu[texto] = boton

        boton.bind(
            "<Enter>",
            lambda evento: boton.config(bg=self.azulClaro)
        )

        boton.bind(
            "<Leave>",
            lambda evento: boton.config(
                bg=self.azulClaro if self.opcionActiva == texto
                else self.azulOscuro
            )
        )

        if texto == self.opcionActiva:
            boton.config(bg=self.azulClaro)

    def crearPanelPrincipal(self):
        self.panelPrincipal = tk.Frame(
            self.ventana,
            bg=self.fondo
        )

        self.panelPrincipal.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.encabezado = tk.Frame(
            self.panelPrincipal,
            bg=self.blanco,
            height=65
        )

        self.encabezado.pack(fill="x")
        self.encabezado.pack_propagate(False)

        self.tituloSeccion = tk.Label(
            self.encabezado,
            text="Panel del coordinador",
            font=("Segoe UI Semibold", 16, "bold"),
            bg=self.blanco,
            fg=self.texto
        )

        self.tituloSeccion.pack(side="left", padx=25)

        tk.Label(
            self.encabezado,
            text="👤",
            font=("Segoe UI Symbol", 17),
            bg="#E1EAF5",
            fg=self.azulClaro,
            padx=10,
            pady=5
        ).pack(side="right", padx=20)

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
            if nombre == texto:
                boton.config(bg=self.azulClaro)
            else:
                boton.config(bg=self.azulOscuro)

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

        self.crearTarjeta(contenedorTarjetas, "Carreras", "—")
        self.crearTarjeta(contenedorTarjetas, "Asignaturas", "—")
        self.crearTarjeta(contenedorTarjetas, "Horarios", "—")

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

    def crearTarjeta(self, contenedor, titulo, cantidad):

        iconos = {
            "Carreras": "▤",
            "Asignaturas": "▣",
            "Horarios": "▦"
        }

        tarjeta = tk.Frame(
            contenedor,
            bg=self.blanco,
            height=105,
            highlightbackground="#DCE3EB",
            highlightthickness=1
        )

        tarjeta.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        tarjeta.pack_propagate(False)

        encabezado = tk.Frame(tarjeta, bg=self.blanco)
        encabezado.pack(fill="x", padx=15, pady=(12, 0))

        tk.Label(
            encabezado,
            text=titulo,
            font=("Segoe UI Semibold", 11),
            bg=self.blanco,
            fg="#475569"
        ).pack(side="left")

        tk.Label(
            encabezado,
            text=iconos.get(titulo, ""),
            font=("Segoe UI Symbol", 16),
            bg="#E8F0FA",
            fg=self.azulClaro,
            padx=8,
            pady=2
        ).pack(side="right")

        tk.Label(
            tarjeta,
            text=cantidad,
            font=("Segoe UI Semibold", 26, "bold"),
            bg=self.blanco,
            fg=self.azulClaro
        ).pack(anchor="w", padx=15)

    def crearAccesoRapido(self, texto, comando):

        opciones = {
            "Registrar datos académicos": "Datos académicos",
            "Generar un nuevo horario": "Generar horarios",
            "Consultar horarios": "Visualizar horarios"
        }

        marco = tk.Frame(
            self.contenido,
            bg=self.blanco,
            highlightbackground="#DCE3EB",
            highlightthickness=1
        )

        marco.pack(fill="x", pady=4)

        accion = lambda: self.seleccionarOpcion(
            opciones[texto], comando
        )

        boton = tk.Button(
            marco,
            text=texto,
            command=accion,
            font=("Segoe UI Semibold", 11),
            bg=self.blanco,
            fg=self.texto,
            activebackground="#E8F0FA",
            relief="flat",
            anchor="w",
            padx=15,
            pady=10,
            cursor="hand2"
        )

        boton.pack(side="left", fill="both", expand=True)

        flecha = tk.Button(
            marco,
            text="❯",
            command=accion,
            font=("Segoe UI Symbol", 12),
            bg=self.blanco,
            fg="#64748B",
            relief="flat",
            cursor="hand2",
            padx=15
        )

        flecha.pack(side="right", fill="y")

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
        self.mostrarSeccion("Datos académicos")

    def mostrarGenerarHorarios(self):
        self.mostrarSeccion("Generar horarios")

    def mostrarHorarios(self):
        self.mostrarSeccion("Visualizar horarios")

    def mostrarModificar(self):
        self.mostrarSeccion("Modificar horarios")

    def mostrarEliminar(self):
        self.mostrarSeccion("Eliminar horarios")

    def mostrarRecuperar(self):
        self.mostrarSeccion("Recuperar horarios")

    def cerrarSesion(self):
        respuesta = messagebox.askyesno(
            "Cerrar sesión",
            "¿Estás seguro de que deseas cerrar sesión?"
        )

        if respuesta:
            if self.coordinador is not None:
                self.coordinador.cerrarSesion()

            self.ventana.destroy()

if __name__ == "__main__":
    ventana = tk.Tk()
    interfaz = InterfazCoordinador(ventana)
    ventana.mainloop()