import tkinter as tk
from tkinter import ttk


class TablaRegistros(tk.Frame):

    def __init__(
        self,
        contenedor,
        encabezados,
        colorFondo="#FFFFFF",
        colorTexto="#123D40",
        colorSeleccion="#DDF1EB",
        nombreEstilo="Registros"
    ):

        super().__init__(
            contenedor,
            bg=colorFondo
        )

        estilo = ttk.Style(self)

        estiloTabla = f"{nombreEstilo}.Treeview"

        estilo.configure(
            estiloTabla,
            background=colorFondo,
            foreground=colorTexto,
            fieldbackground=colorFondo,
            rowheight=35,
            font=("Segoe UI", 10)
        )

        estilo.configure(
            f"{estiloTabla}.Heading",
            background=colorSeleccion,
            foreground=colorTexto,
            font=("Segoe UI", 10, "bold")
        )

        estilo.map(
            estiloTabla,
            background=[("selected", colorSeleccion)],
            foreground=[("selected", colorTexto)]
        )

        self.tabla = ttk.Treeview(
            self,
            columns=tuple(encabezados.keys()),
            show="headings",
            selectmode="browse",
            style=estiloTabla
        )

        for columna, titulo in encabezados.items():

            self.tabla.heading(
                columna,
                text=titulo
            )

            self.tabla.column(
                columna,
                width=100,
                minwidth=65,
                anchor="center",
                stretch=True
            )

        barraVertical = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.tabla.yview
        )

        self.tabla.configure(
            yscrollcommand=barraVertical.set
        )

        barraVertical.pack(
            side="right",
            fill="y"
        )

        self.tabla.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Diagnóstico temporal
        self.after(500, self.comprobarTabla)

    def comprobarTabla(self):

        print("\n--- DIAGNÓSTICO DE TABLA ---")

        print(
            "Contenedor:",
            self.winfo_width(),
            self.winfo_height()
        )

        print(
            "Tabla:",
            self.tabla.winfo_width(),
            self.tabla.winfo_height()
        )

        print(
            "Columnas:",
            self.tabla["columns"]
        )

        print(
            "Registros:",
            len(self.tabla.get_children())
        )

        print(
            "Contenedor visible:",
            self.winfo_ismapped()
        )

        print(
            "Tabla visible:",
            self.tabla.winfo_ismapped()
        )

        print("----------------------------\n")

    def limpiar(self):

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

    def agregarFila(self, valores):

        return self.tabla.insert(
            "",
            "end",
            values=valores
        )

    def obtenerSeleccion(self):

        seleccion = self.tabla.selection()

        if not seleccion:
            return None

        return self.tabla.item(
            seleccion[0],
            "values"
        )