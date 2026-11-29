from typing import Protocol
from Persistencia import GestorAcademico, GestorAula


class IFachadaAcademica(Protocol):

    def cargarDatosAcademicos(self) -> None:
        ...

    def prepararDatosAcademicos(self) -> None:
        ...


class FachadaAcademica:

    def __init__(self, gestorHorario):
        self._gestorAcademico = GestorAcademico
        self._gestorAula = GestorAula
        self._gestorHorario = gestorHorario

    def cargarDatosAcademicos(self):
        self._gestorAcademico.cargarInstancias()
        self._gestorAula.cargarInstancias()
        self._gestorHorario.cargarHorarios()

    def prepararDatosAcademicos(self):
        self._gestorAcademico.asegurarCargado()
        self._gestorAula.obtenerTodas()