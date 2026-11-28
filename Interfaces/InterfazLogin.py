import tkinter as tk
from tkinter import messagebox
from Persistencia import GestorUsuario
from .Componentes.BotonRedondeado import BotonRedondeado
from .Componentes.FigurasSuaves import crearFiguraSuave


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
            icono_ojo = "👁"
            self.create_text(
                ancho - 22,
                alto / 2,
                text=icono_ojo,
                fill="#25877D",
                font=("Segoe UI Symbol", 13),
                tags="btn_ojo",
            )
            if not self.mostrando_password and not self._esta_vacio():
                # Línea diagonal sutil sobre el ojo cuando está oculta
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


class InterfazLogin:

    def __init__(self, ventana, al_iniciar_sesion=None):
        self.ventana = ventana
        self.al_iniciar_sesion = al_iniciar_sesion

        self.ventana.title("ClassPlaner - Iniciar sesión")
        self.ventana.geometry("980x580")
        self.ventana.minsize(860, 520)

        self.verdeOscuro = "#123D40"
        self.verdeClaro = "#25877D"
        self.fondoDerecho = "#F4F8F7"
        self.blanco = "#FFFFFF"
        self.textoOscuro = "#123D40"
        self.textoSecundario = "#64748B"
        self.borde = "#D4E4E0"

        self.ventana.configure(bg=self.fondoDerecho)

        # Carga las cuentas desde Datos/cuentasUsuario.json
        GestorUsuario.cargarInstancias()

        self._construir_interfaz()

    def _construir_interfaz(self):
        self.contenedor = tk.Frame(self.ventana, bg=self.fondoDerecho)
        self.contenedor.pack(fill="both", expand=True)

        # Panel izquierdo (Branding) - 42% del ancho
        self.panelIzquierdo = tk.Canvas(
            self.contenedor,
            bg=self.verdeOscuro,
            highlightthickness=0,
            bd=0,
        )
        self.panelIzquierdo.place(relx=0, rely=0, relwidth=0.42, relheight=1.0)
        self.panelIzquierdo.bind("<Configure>", self._dibujar_panel_izquierdo)

        # Panel derecho (Formulario) - 58% del ancho
        self.panelDerecho = tk.Canvas(
            self.contenedor,
            bg=self.fondoDerecho,
            highlightthickness=0,
            bd=0,
        )
        self.panelDerecho.place(relx=0.42, rely=0, relwidth=0.58, relheight=1.0)
        self.panelDerecho.bind("<Configure>", self._dibujar_panel_derecho)

        # Contenedor centrado para los controles del formulario derecho
        self.frameForm = tk.Frame(self.panelDerecho, bg=self.fondoDerecho)
        self.frameForm.place(relx=0.5, rely=0.48, anchor="center", width=390)

        tk.Label(
            self.frameForm,
            text="Iniciar sesión",
            font=("Segoe UI", 24, "bold"),
            bg=self.fondoDerecho,
            fg=self.textoOscuro,
        ).pack(anchor="w")

        tk.Label(
            self.frameForm,
            text="Ingresa tus credenciales para continuar.",
            font=("Segoe UI", 10),
            bg=self.fondoDerecho,
            fg=self.textoSecundario,
        ).pack(anchor="w", pady=(4, 24))

        # Campo Usuario
        tk.Label(
            self.frameForm,
            text="Usuario",
            font=("Segoe UI Semibold", 10),
            bg=self.fondoDerecho,
            fg=self.textoOscuro,
        ).pack(anchor="w", pady=(0, 6))

        self.campoUsuario = CampoEntradaRedondeado(
            self.frameForm,
            placeholder="Ingresa tu usuario",
            icono_izq="👤",
            es_password=False,
            colorFondo=self.blanco,
            colorBorde=self.borde,
            colorFoco=self.verdeClaro,
            radio=14,
            alto=46,
            al_enter=self._ir_a_password,
        )
        self.campoUsuario.pack(fill="x", pady=(0, 16))

        # Campo Contraseña
        tk.Label(
            self.frameForm,
            text="Contraseña",
            font=("Segoe UI Semibold", 10),
            bg=self.fondoDerecho,
            fg=self.textoOscuro,
        ).pack(anchor="w", pady=(0, 6))

        self.campoPassword = CampoEntradaRedondeado(
            self.frameForm,
            placeholder="Ingresa tu contraseña",
            icono_izq="🔒",
            es_password=True,
            colorFondo=self.blanco,
            colorBorde=self.borde,
            colorFoco=self.verdeClaro,
            radio=14,
            alto=46,
            al_enter=self.iniciar_sesion,
        )
        self.campoPassword.pack(fill="x", pady=(0, 26))

        # Botón Iniciar sesión
        self.btnIngresar = BotonRedondeado(
            self.frameForm,
            texto="Iniciar sesión",
            comando=self.iniciar_sesion,
            colorFondo=self.verdeClaro,
            colorHover=self.verdeOscuro,
            colorTexto=self.blanco,
            radio=23,
            alto=46,
            alineacion="center",
        )
        self.btnIngresar.pack(fill="x")

        # Pie de página inferior derecho
        tk.Label(
            self.panelDerecho,
            text="Sistema de gestión académica",
            font=("Segoe UI", 9),
            bg=self.fondoDerecho,
            fg="#94A3B8",
        ).place(relx=0.5, rely=0.93, anchor="center")

    def _dibujar_panel_izquierdo(self, evento=None):
        c = self.panelIzquierdo
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w <= 2 or h <= 2:
            return

        # Círculos decorativos translúcidos (superior derecho e inferior izquierdo)
        c.create_oval(w - 115, -75, w + 115, 155, fill="#194B4E", outline="")
        c.create_oval(-95, h - 180, 155, h + 70, fill="#194B4E", outline="")

        cx = w / 2
        cy = h / 2

        # Cuadro redondeado con icono de calendario
        self.imgBadge = crearFiguraSuave(
            ancho=76,
            alto=76,
            radio=20,
            colorFondo=self.verdeClaro,
        )
        c.create_image(cx - 38, cy - 155, image=self.imgBadge, anchor="nw")
        c.create_text(
            cx,
            cy - 117,
            text="📅",
            font=("Segoe UI Symbol", 28),
            fill=self.blanco,
        )

        # Título principal
        c.create_text(
            cx,
            cy - 45,
            text="ClassPlaner",
            font=("Segoe UI", 26, "bold"),
            fill=self.blanco,
        )

        # Subtítulo
        c.create_text(
            cx,
            cy - 12,
            text="GESTIÓN DE HORARIOS ACADÉMICOS",
            font=("Segoe UI", 9, "bold"),
            fill="#A3CEC8",
        )

        # Línea divisoria
        c.create_line(
            cx - 95,
            cy + 14,
            cx + 95,
            cy + 14,
            fill="#366264",
            width=1,
        )

        # Descripción
        c.create_text(
            cx,
            cy + 52,
            text="Organiza, planifica y administra\ntus horarios en un solo lugar.",
            font=("Segoe UI", 10),
            fill="#D4E8E5",
            justify="center",
        )

        # Pie de página izquierdo
        c.create_text(
            cx,
            h - 32,
            text="ClassPlaner · Grupo 5",
            font=("Segoe UI", 9),
            fill="#94BDB8",
        )

    def _dibujar_panel_derecho(self, evento=None):
        c = self.panelDerecho
        c.delete("decoracion")
        h = c.winfo_height()
        if h <= 2:
            return
        # Continuación del círculo superior en el borde izquierdo del panel blanco
        c.create_oval(-115, -75, 115, 155, fill="#7FA5A2", outline="", tags="decoracion")
        c.tag_lower("decoracion")

    def _ir_a_password(self):
        self.campoPassword.entry.focus_set()

    def iniciar_sesion(self):
        usuario = self.campoUsuario.obtener_valor()
        contrasena = self.campoPassword.obtener_valor()

        if not usuario or not contrasena:
            messagebox.showwarning(
                "Campos incompletos",
                "Por favor, ingresa tu usuario y contraseña.",
            )
            return

        # Recarga instancias para reflejar cambios recientes en cuentasUsuario.json
        GestorUsuario.cargarInstancias()
        usuario_obj = GestorUsuario.autenticar(usuario, contrasena)

        if usuario_obj is None:
            messagebox.showerror(
                "Acceso denegado",
                "Usuario o contraseña incorrectos, o la cuenta se encuentra inactiva.",
            )
            return

        if self.al_iniciar_sesion is not None:
            self.al_iniciar_sesion(usuario_obj)
        else:
            self._abrir_panel_por_rol(usuario_obj)

    def _abrir_panel_por_rol(self, usuario_obj):
        # Limpia la ventana actual y abre la interfaz correspondiente al rol
        for widget in self.ventana.winfo_children():
            widget.destroy()

        if usuario_obj.rol == "Coordinador":
            from .InterfazCoordinador import InterfazCoordinador
            InterfazCoordinador(self.ventana, coordinador=usuario_obj)
        elif usuario_obj.rol == "Administrador":
            messagebox.showinfo(
                "Bienvenido Administrador",
                f"Sesión iniciada como {usuario_obj.nombreUsuario}.\n"
                "(La interfaz gráfica de Administrador aún no está creada; puedes integrarla aquí).",
            )
            self._construir_interfaz()


if __name__ == "__main__":
    ventana = tk.Tk()
    InterfazLogin(ventana)
    ventana.mainloop()