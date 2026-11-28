from datetime import datetime


class JornadaAcademica:
    def __init__(self, horaClase, turno=None):
        self.horaClase = horaClase.strip()
        self.turno = turno or self._inferirTurno(self.horaClase)

    @property
    def horaInicio(self):
        partes = self.horaClase.split("-")
        return partes[0].strip() if len(partes) == 2 else ""

    @property
    def horaFin(self):
        partes = self.horaClase.split("-")
        return partes[1].strip() if len(partes) == 2 else ""

    @staticmethod
    def _aMinutos(hora):
        try:
            h, m = hora.strip().split(":")
            h_int, m_int = int(h), int(m)
            if 0 <= h_int <= 23 and 0 <= m_int <= 59:
                return h_int * 60 + m_int
        except (ValueError, AttributeError):
            pass
        return -1

    @staticmethod
    def _inferirTurno(horaClase):
        partes = horaClase.split("-")
        if len(partes) != 2:
            return "General"
        inicio = JornadaAcademica._aMinutos(partes[0])
        if inicio < 0:
            return "General"
        if inicio < 13 * 60:
            return "Matutina"
        if inicio < 18 * 60:
            return "Vespertina"
        return "Nocturna"

    @staticmethod
    def validarFormatoHoraClase(horaClase):
        if not isinstance(horaClase, str) or "-" not in horaClase:
            return False
        partes = horaClase.split("-")
        if len(partes) != 2:
            return False
        try:
            t1 = datetime.strptime(partes[0].strip(), "%H:%M")
            t2 = datetime.strptime(partes[1].strip(), "%H:%M")
            return t1 < t2
        except ValueError:
            return False

    def enMinutos(self):
        return self._aMinutos(self.horaInicio), self._aMinutos(self.horaFin)

    def seSolapaCon(self, otraJornada):
        i1, f1 = self.enMinutos()
        i2, f2 = otraJornada.enMinutos()
        if i1 < 0 or f1 < 0 or i2 < 0 or f2 < 0:
            return False
        return i1 < f2 and i2 < f1

    def editarHoraClase(self, nuevaHora=None):
        if nuevaHora is None:
            nuevaHora = input("Ingrese la nueva hora de clases (HH:MM-HH:MM): ").strip()
        if not self.validarFormatoHoraClase(nuevaHora):
            print("Formato de hora inválido. Use HH:MM-HH:MM y asegure que inicio < fin.")
            return False
        self.horaClase = nuevaHora.strip()
        self.turno = self._inferirTurno(self.horaClase)
        print("Hora de clases modificada correctamente.")
        return True

    def aDiccionario(self):
        return {
            "horaClase": self.horaClase,
            "turno": self.turno,
        }

    @staticmethod
    def desdeDiccionario(d):
        return JornadaAcademica(d.get("horaClase", ""), d.get("turno"))

    def __str__(self):
        return f"{self.horaClase} ({self.turno})"


# Alias de compatibilidad con versiones anteriores
JordanaAcademica = JornadaAcademica
