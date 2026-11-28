from Clases.Aula import Aula


class AulaPractica(Aula):
    def __init__(self, nombre, cantidadMesas, cantidadSillas, cantidadEquipos, estado="Valida", id_aula=None):
        super().__init__(nombre, cantidadMesas, cantidadSillas, estado=estado, id_aula=id_aula)
        self.cantidadEquipos = int(cantidadEquipos)
        self.tipo = "practica"

    def verificarCapacidad(self, cantidadEstudiantes):
        if not super().verificarCapacidad(cantidadEstudiantes):
            return False
        return self.cantidadEquipos >= int(cantidadEstudiantes)

    def aDiccionario(self):
        datos = super().aDiccionario()
        datos["equipos"] = self.cantidadEquipos
        return datos

    def descripcion(self):
        return (
            f"Aula Práctica '{self.nombre}' | Mesas: {self.cantidadMesas} | "
            f"Sillas: {self.cantidadSillas} | Equipos: {self.cantidadEquipos} | Estado: {self.estado}"
        )
