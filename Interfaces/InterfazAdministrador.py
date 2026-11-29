import tkinter as tk
from tkinter import ttk, messagebox

from Clases.Eventos import Eventos
from .Componentes.BotonRedondeado import BotonRedondeado
from .Componentes.TarjetaRedondeada import TarjetaRedondeada
from .Componentes.FigurasSuaves import crearFiguraSuave
from Persistencia import GestorUsuario, GestorLog
from Clases.Administrador import Administrador

class CampoEntradaRedondeado(tk.Canvas):
    """Campo de texto con bordes redondeados, placeholder, icono izquierdo y botón de ojo opcional."""

    def __init__(
        self,
        contenedor,
        placeholder,
        icono_izq="",
        es_password=False,
        colorFondo="#FFFFFF",
        colorBorde="#D4E4E0",
        colorFoco="#25877D",
        colorTexto="#123D40",
        colorPlaceholder="#94A3B8",
        radio=14,
        alto=46,
        al_enter=None,
    ):
        super().__init__(
            contenedor,
            height=alto,
            bg=contenedor.cget("bg"),
            highlightthickness=0,
            bd=0,
        )
        self.placeholder = placeholder
        self.icono_izq = icono_izq
        self.es_password = es_password
        self.mostrando_password = False
        self.colorFondo = colorFondo
        self.colorBorde = colorBorde
        self.colorFoco = colorFoco
        self.colorTexto = colorTexto
        self.colorPlaceholder = colorPlaceholder
        self.radio = radio
        self.al_enter = al_enter
        self.tiene_foco = False
        self.imagenFondo = None

        self.entry = tk.Entry(
            self,
            font=("Segoe UI", 10),
            bg=self.colorFondo,
            fg=self.colorPlaceholder,
            insertbackground=self.colorTexto,
            relief="flat",
            bd=0,
            highlightthickness=0,
        )
        self.entry.insert(0, self.placeholder)

        self.entry.bind("<FocusIn>", self._al_enfocar)
        self.entry.bind("<FocusOut>", self._al_desenfocar)
        if self.al_enter:
            self.entry.bind("<Return>", lambda e: self.al_enter())

        self.bind("<Configure>", self._dibujar)
        self.bind("<Button-1>", self._al_click_canvas)

    def _dibujar(self, evento=None):
        self.delete("all")
        ancho = self.winfo_width()
        alto = self.winfo_height()
        if ancho <= 2 or alto <= 2:
            return

        borde_actual = self.colorFoco if self.tiene_foco else self.colorBorde
        grosor = 2 if self.tiene_foco else 1

        self.imagenFondo = crearFiguraSuave(
            ancho=ancho,
            alto=alto,
            radio=self.radio,
            colorFondo=self.colorFondo,
            colorBorde=borde_actual,
            grosor=grosor,
        )
        self.create_image(0, 0, image=self.imagenFondo, anchor="nw")

        x_inicio_entry = 14
        if self.icono_izq:
            self.create_text(
                22,
                alto / 2,
                text=self.icono_izq,
                fill="#25877D",
                font=("Segoe UI Symbol", 13),
            )
            x_inicio_entry = 40

        x_fin_entry = ancho - 14
        if self.es_password:
            x_fin_entry = ancho - 42
            self.create_text(
                ancho - 22,
                alto / 2,
                text="👁",
                fill="#25877D",
                font=("Segoe UI Symbol", 13),
                tags="btn_ojo",
            )
            if not self.mostrando_password and not self._esta_vacio():
                self.create_line(
                    ancho - 29,
                    alto / 2 + 6,
                    ancho - 15,
                    alto / 2 - 6,
                    fill="#25877D",
                    width=1.5,
                    tags="btn_ojo",
                )

        ancho_entry = max(20, x_fin_entry - x_inicio_entry)
        self.create_window(
            x_inicio_entry,
            alto / 2,
            window=self.entry,
            anchor="w",
            width=ancho_entry,
            height=alto - 14,
        )

    def _esta_vacio(self):
        return self.entry.get() == self.placeholder and self.entry.cget("fg") == self.colorPlaceholder

    def _al_enfocar(self, evento=None):
        self.tiene_foco = True
        if self._esta_vacio():
            self.entry.delete(0, tk.END)
            self.entry.config(fg=self.colorTexto)
            if self.es_password and not self.mostrando_password:
                self.entry.config(show="•")
        self._dibujar()

    def _al_desenfocar(self, evento=None):
        self.tiene_foco = False
        if not self.entry.get():
            self.entry.config(show="", fg=self.colorPlaceholder)
            self.entry.insert(0, self.placeholder)
        self._dibujar()

    def _al_click_canvas(self, evento):
        if self.es_password and evento.x >= self.winfo_width() - 40:
            self.alternar_password()
        else:
            self.entry.focus_set()

    def alternar_password(self):
        self.mostrando_password = not self.mostrando_password
        if not self._esta_vacio():
            self.entry.config(show="" if self.mostrando_password else "•")
        self._dibujar()

    def obtener_valor(self):
        if self._esta_vacio():
            return ""
        return self.entry.get().strip()

    def limpiar(self):
        self.entry.delete(0, tk.END)
        self.entry.config(show="", fg=self.colorPlaceholder)
        self.entry.insert(0, self.placeholder)
        self.mostrando_password = False
        self._dibujar()

class InterfazAdmin:

    def __init__(self, ventana, administrador=None):
        self.ventana = ventana
        self.administrador = administrador

        self.ventana.title("ClassPlaner - Administrador")
        self.ventana.geometry("1100x650")
        self.ventana.minsize(900, 550)
        self.ventana.configure(bg="#F1F5F9")

        self.rojo = "#B42318"
        self.rojoOscuro = "#912018"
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
            ("🏠", "Inicio", self.mostrarInicio),
            ("✚", "Cuentas", self.mostrarInterfazCunenta),
            ("⊞", "Logs", self.mostrarLogs)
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
                text="Panel del administrador",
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

    def crearAccesoRapido(self, texto, comando):

        opciones = {
            "Registrar Cuentas": "Cuentas",
            "Logs de actividad": "Logs",
            "Editar Cuentas": "Cuentas"
        }

        iconos = {
            "Registrar Cuentas": "▤",
            "Logs de actividad": "⊞",
            "Editar Cuentas": "✎"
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
        self.tituloSeccion.config(text="Panel del administrador")

        nombre = "Administrador"

        if self.administrador is not None:
            nombre = self.administrador.usuario

        tk.Label(
            self.contenido,
            text=f"Bienvenido, {nombre}",
            font=("Segoe UI Semibold", 25, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenido,
            text="Administra las cuentas y revisa la actividad del sistema desde este panel.",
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
            "Registrar Cuentas",
            self.mostrarInterfazCunenta
        )

        self.crearAccesoRapido(
            "Logs de actividad",
            self.mostrarLogs
        )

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

    def mostrarlistaCuentas(self):
        self.limpiarContenido()
        self.tituloSeccion.config(text="Cuentas")

        tk.Label(
            self.contenido,
            text="Lista de cuentas de usuario",
            font=("Segoe UI Semibold", 24, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenido,
            text="Gestiona las cuentas de usuario desde esta sección.",
            font=("Segoe UI ", 12),
            bg=self.fondo,
            fg="#475569"
        ).pack(anchor="w", pady=(5, 25))

        # Aquí puedes agregar la lógica para mostrar la lista de cuentas

        self.cuentas = self.administrador.listarCuentas()
        for cuenta in self.cuentas:
            tarjeta = tk.Frame(
                self.contenido,
                bg=self.blanco,
                highlightbackground=self.borde,
                highlightthickness=1
            )
            tarjeta.pack(fill="x", pady=6)

            info = tk.Frame(tarjeta, bg=self.blanco)
            info.pack(side="left", padx=20, pady=14)

            tk.Label(
                info,
                text=cuenta[1],
                font=("Segoe UI Semibold", 13),
                bg=self.blanco,
                fg=self.texto
            ).pack(anchor="w")

            colorEstado = self.verdeClaro if cuenta[3] == "Activo" else "#B42318"

            tk.Label(
                info,
                text=f"{cuenta[2]}  •  {cuenta[3]}",
                font=("Segoe UI", 10),
                bg=self.blanco,
                fg=colorEstado
            ).pack(anchor="w")

            tk.Button(
                tarjeta,
                text="Editar",
                command=lambda c=cuenta: self.crearFormularioEdicionCuentas(c[1], c[2], c[3]),
                bg=self.verdeClaro,
                fg=self.blanco,
                activebackground=self.verdeOscuro,
                activeforeground=self.blanco,
                relief="flat",
                bd=0,
                cursor="hand2",
                padx=18,
                pady=6
            ).pack(side="right", padx=20)

            tk.Button(
                tarjeta,
                text="Eliminar",
                command=lambda c=cuenta: self.eliminarCuenta(c[2], c[1]),
                bg=self.rojo,
                fg=self.blanco,
                activebackground=self.verdeOscuro,
                activeforeground=self.blanco,
                relief="flat",
                bd=0,
                cursor="hand2",
                padx=18,
                pady=6
            ).pack(side="right", padx=20)

    def mostrarInterfazCunenta(self):
        self.limpiarContenido()
        tk.Label(
                    self.contenido,
                    text="Creación de cuentas",
                    font=("Segoe UI Semibold", 24, "bold"),
                    bg=self.fondo,
                    fg=self.texto
                ).pack(anchor="w")

        tk.Label(
                    self.contenido,
                    text="Gestiona la creacion/edicion/eliminacion de cuentas de usuario.",
                    font=("Segoe UI ", 12),
                    bg=self.fondo,
                    fg="#475569"
                ).pack(anchor="w", pady=(5, 25))

        tk.Label(
            self.contenido,
            text="¿Que desea hacer?",
            font=("Segoe UI Semibold", 17, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w", pady=(20, 10))

        self.crearAccesoRapido("Registrar Cuentas", self.crearFormularioCuentas)
        self.crearAccesoRapido("Editar Cuentas", self.mostrarlistaCuentas)

    # Registro de cuentas
    def crearFormularioCuentas(self):
        # Aquí puedes implementar la lógica para crear el formulario de creación de cuentas
        self.limpiarContenido()
        tk.Label(
            self.contenido,
            text="Formulario de creación de cuentas",
            font=("Segoe UI Semibold", 24, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenido,
            text="Rellena los campos para crear una nueva cuenta de usuario.",
            font=("Segoe UI ", 12),
            bg=self.fondo,
            fg="#475569"
        ).pack(anchor="w", pady=(5, 25))

        #campo Usuario
        tk.Label(
            self.contenido,
            text="Nombre de usuario:",
            font=("Segoe UI", 12),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", padx=20, pady=(10, 5))

        self.campoUsuario = CampoEntradaRedondeado(
            self.contenido,
            placeholder="Nombre de usuario",
            icono_izq="👤",
            es_password=False,
            colorFondo=self.blanco,
            colorBorde=self.borde,
            colorFoco=self.verdeClaro,
            colorTexto=self.texto,
            colorPlaceholder="#94A3B8",
            radio=14,
            alto=46
        )
        self.campoUsuario.pack(fill="x", padx=20, pady=(0, 20))

        #campo Contraseña
        tk.Label(
            self.contenido,
            text="Contraseña:",
            font=("Segoe UI", 12),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", padx=20, pady=(10, 5))

        self.campoContrasena = CampoEntradaRedondeado(
            self.contenido,
            placeholder="Contraseña",
            icono_izq="🔒",
            es_password=True,
            colorFondo=self.blanco,
            colorBorde=self.borde,
            colorFoco=self.verdeClaro,
            colorTexto=self.texto,
            colorPlaceholder="#94A3B8",
            radio=14,
            alto=46
        )
        self.campoContrasena.pack(fill="x", padx=20, pady=(0, 20))

        #campo Confirmar Contraseña
        tk.Label(
            self.contenido,
            text="Confirmar Contraseña:",
            font=("Segoe UI", 12),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", padx=20, pady=(10, 5))

        self.campoConfirmarContrasena = CampoEntradaRedondeado(
            self.contenido,
            placeholder="Confirmar Contraseña",
            icono_izq="🔒",
            es_password=True,
            colorFondo=self.blanco,
            colorBorde=self.borde,
            colorFoco=self.verdeClaro,
            colorTexto=self.texto,
            colorPlaceholder="#94A3B8",
            radio=14,
            alto=46
        )
        self.campoConfirmarContrasena.pack(fill="x", padx=20, pady=(0, 20))

        #campo Rol
        tk.Label(
            self.contenido,
            text="Rol:",
            font=("Segoe UI", 12),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", padx=20, pady=(10, 5))

        self.comboRol = ttk.Combobox(
            self.contenido,
            values=["Administrador", "Coordinador"],
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.comboRol.pack(fill="x", padx=20, pady=(0, 20))

        #boton Crear Cuenta
        BotonRedondeado(
            self.contenido,
            texto="Crear Cuenta",
            comando=self.registrarCuenta,
            colorFondo=self.verdeClaro,
            colorHover="#1E6B66",
            colorTexto=self.blanco,
            radio=18,
            alto=46,
            alineacion="center"
        ).pack(pady=20)

        self.mensajeError = tk.Label(  # Usa ctk.CTkLabel si el resto de tu archivo usa CustomTkinter
            self.contenido, 
            text="", 
            fg="red",                  # Usa text_color="red" si es CTkLabel
            bg=self.contenido.cget("bg") # Opcional: para que tenga el mismo color de fondo
        )
        self.mensajeError.pack(pady=10)

    def registrarCuenta(self):
        self.usuario=self.campoUsuario.obtener_valor()
        self.contrasena=self.campoContrasena.obtener_valor()
        self.contrasenaConfirm = self.campoConfirmarContrasena.obtener_valor()
        self.rol=self.comboRol.get()

        if self.contrasena != self.contrasenaConfirm:
            mnsj = "Las contraseñas no coinciden"
            self.mensajeError.configure(text=mnsj, fg="red")
            return

        self.validar = self.administrador.registrarCuenta(self.rol, self.usuario, self.contrasena)

        if self.validar:
            mnsj = f"Cuenta '{self.usuario}' ({self.rol}) creada correctamente."
            self.mensajeError.configure(text=mnsj, fg="green")
        else:
            mnsj = "Error: Ese nombre de usuario ya existe."
            self.mensajeError.configure(text=mnsj, fg="red")

    # Edicion de cuentas
    def crearFormularioEdicionCuentas(self, usuario, rol, contrasena):
        # Aquí puedes implementar la lógica para crear el formulario de edición de cuentas
        self.limpiarContenido()
        tk.Label(
            self.contenido,
            text="Formulario de edición de cuentas",
            font=("Segoe UI Semibold", 24, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        tk.Label(
            self.contenido,
            text=f"Editando la cuenta: {usuario} ({rol})",
            font=("Segoe UI ", 12),
            bg=self.fondo,
            fg="#475569"
        ).pack(anchor="w", pady=(5, 25))

        # Aquí puedes agregar los campos y botones necesarios para editar la cuenta

        tk.Label(
            self.contenido,
            text="Usuario actual: " + usuario,
            font=("Segoe UI ", 12),
            bg=self.fondo,
            fg="#475569"
        ).pack(anchor="w", pady=(5, 25))

        # campo Nueva Contraseña
        tk.Label(
            self.contenido,
            text="Nueva Contraseña:",
            font=("Segoe UI", 12),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", padx=20, pady=(10, 5))

        self.campoContrasena = CampoEntradaRedondeado(
            self.contenido,
            placeholder="Nueva Contraseña",
            icono_izq="🔒",
            es_password=True,
            colorFondo=self.blanco,
            colorBorde=self.borde,
            colorFoco=self.verdeClaro,
            colorTexto=self.texto,
            colorPlaceholder="#94A3B8",
            radio=14,
            alto=46
        )
        self.campoContrasena.pack(fill="x", padx=20, pady=(0, 20))

        # campo Confirmar Contraseña
        tk.Label(
            self.contenido,
            text="Confirmar Nueva Contraseña:",
            font=("Segoe UI", 12),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", padx=20, pady=(10, 5))

        self.campoConfirmarContrasena = CampoEntradaRedondeado(
            self.contenido,
            placeholder="Confirmar Nueva Contraseña",
            icono_izq="🔒",
            es_password=True,
            colorFondo=self.blanco,
            colorBorde=self.borde,
            colorFoco=self.verdeClaro,
            colorTexto=self.texto,
            colorPlaceholder="#94A3B8",
            radio=14,
            alto=46
         )
        self.campoConfirmarContrasena.pack(fill="x", padx=20, pady=(0, 20))

        # campo estado
        tk.Label(
            self.contenido,
            text="Estado:",
            font=("Segoe UI", 12),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", padx=20, pady=(10, 5))

        self.comboEstado = ttk.Combobox(
            self.contenido,
            values=["Activo", "Inactivo"],
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.comboEstado.pack(fill="x", padx=20, pady=(0, 20))

        #boton confirmar y cancelar
        BotonRedondeado(
            self.contenido,
            texto="Confirmar Cambios",
            comando=lambda: self.confirmarEdicion(usuario, rol, contrasena),
            colorFondo=self.verdeClaro,
            colorHover="#1E6B66",
            colorTexto=self.blanco,
            radio=18,
            alto=46,
            alineacion="center"
        ).pack(pady=20)

        botonCancelar = BotonRedondeado(
            self.contenido,
            texto="Cancelar",
            comando=self.mostrarlistaCuentas,
            colorFondo="#D4E4E0",
            colorHover="#B6DAD4",
            colorTexto=self.textoSecundario,
            radio=18,
            alto=46,
            alineacion="center"
        )
        botonCancelar.pack(pady=20)

        #mensaje de exito
        self.mensajeError = tk.Label(
            self.contenido, 
            text="", 
            fg="red",                  
            bg=self.contenido.cget("bg") 
        )
        self.mensajeError.pack(pady=10)

    def confirmarEdicion(self, usuario, rol, contrasena):
        nueva_contrasena = self.campoContrasena.obtener_valor()
        confirmar_contrasena = self.campoConfirmarContrasena.obtener_valor()
        nuevo_estado = self.comboEstado.get()

        if nueva_contrasena != confirmar_contrasena:
            mnsj = "Las contraseñas no coinciden"
            self.mensajeError.configure(text=mnsj, fg="red")
            return

        resultado, mnsj = self.administrador.modificarCuenta(rol, usuario, nueva_contrasena, nuevo_estado)

        if resultado:
            mnsj = f"Cuenta '{usuario}' ({rol}) modificada correctamente."
            self.mensajeError.configure(text=mnsj, fg="green")
        else:
            self.mensajeError.configure(text=mnsj, fg="red")

    def eliminarCuenta(self, rol, usuario):
        respuesta = messagebox.askyesno(
            "Eliminar cuenta",
            f"¿Estás seguro de que deseas eliminar la cuenta '{usuario}'?"
        )

        if respuesta:
            resultado, mnsj = self.administrador.eliminarCuenta(rol, usuario)
            if resultado:
                messagebox.showinfo("Éxito", mnsj)
                self.mostrarlistaCuentas()
            else:
                messagebox.showerror("Error", mnsj)

    # Logs
    def mostrarLogs(self):
        self.limpiarContenido()
        self.tituloSeccion.config(text="Logs")

        tk.Label(
            self.contenido,
            text="Registro de actividad",
            font=("Segoe UI Semibold", 24, "bold"),
            bg=self.fondo,
            fg=self.texto
        ).pack(anchor="w")

        logs = list(reversed(GestorLog.cargar()))

        tk.Label(
            self.contenido,
            text=f"{len(logs)} eventos registrados. Los más recientes aparecen primero.",
            font=("Segoe UI", 12),
            bg=self.fondo,
            fg=self.textoSecundario
        ).pack(anchor="w", pady=(5, 15))

        tk.Button(
            self.contenido,
            text="Actualizar",
            command=self.mostrarLogs,
            bg=self.verdeClaro,
            fg=self.blanco,
            activebackground=self.verdeOscuro,
            activeforeground=self.blanco,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=18,
            pady=6
        ).pack(anchor="e", pady=(0, 10))

        if not logs:
            tk.Label(
                self.contenido,
                text="Todavía no hay actividad registrada.",
                font=("Segoe UI", 12),
                bg=self.fondo,
                fg=self.textoSecundario
            ).pack(anchor="w", pady=20)
            return

        estilo = ttk.Style()
        estilo.configure("Logs.Treeview", rowheight=30, font=("Segoe UI", 10))
        estilo.configure("Logs.Treeview.Heading", font=("Segoe UI Semibold", 10))

        marco = tk.Frame(
            self.contenido,
            bg=self.blanco,
            highlightbackground=self.borde,
            highlightthickness=1
        )
        marco.pack(fill="both", expand=True)

        columnas = ("fecha", "usuario", "rol", "accion", "detalle")
        encabezados = ("Fecha", "Usuario", "Rol", "Acción", "Detalle")
        anchos = (150, 120, 120, 170, 320)

        tabla = ttk.Treeview(
            marco,
            columns=columnas,
            show="headings",
            style="Logs.Treeview"
        )

        for col, texto, ancho in zip(columnas, encabezados, anchos):
            tabla.heading(col, text=texto)
            tabla.column(col, width=ancho, minwidth=80, anchor="w")

        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        tabla.pack(side="left", fill="both", expand=True)

        tabla.tag_configure("peligro", foreground=self.rojo)

        for log in logs:
            accion = log.get("accion", "")
            peligro = "Eliminar" in accion or "fallido" in accion.lower()
            tabla.insert(
                "",
                "end",
                values=(
                    log.get("fecha", ""),
                    log.get("usuario", ""),
                    log.get("rol", ""),
                    accion,
                    log.get("detalle", "")
                ),
                tags=("peligro",) if peligro else ()
            )

    def cerrarSesion(self):
        respuesta = messagebox.askyesno(
            "Cerrar sesión",
            "¿Estás seguro de que deseas cerrar sesión?"
        )

        if respuesta:
            if self.administrador is not None:
                self.administrador.cerrarSesion()
            Eventos.notificar("Cierre de sesión")
            Eventos.limpiarSesion()
            self.ventana.destroy()

if __name__ == "__main__":
    ventana = tk.Tk()
    interfaz = InterfazAdmin(ventana)
    ventana.mainloop()