import json
import os
from datetime import datetime
from Clases import Aula, Docente, JornadaAcademica


class Horario:
    RUTA = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "Datos",
        "horarios.json",
    )
    DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes")

    def __init__(
        self,
        id,
        coordinador,
        carrera,
        asignatura,
        semestre,
        paralelo,
        dia,
        jornada: JornadaAcademica.JornadaAcademica,
        docente: Docente.Docente,
        aula: Aula.Aula = None,
        periodo=None,
        curso=None,
        nombreHorario=None,
    ):
        self.id = str(id)
        self.coordinador = coordinador
        self.periodo = periodo
        self.carrera = carrera
        self.asignatura = asignatura
        self.curso = curso
        self.semestre = semestre
        self.paralelo = paralelo
        self.dia = dia
        self.jornada = jornada
        self.docente = docente
        self.aula = aula
        self.nombreHorario = nombreHorario or (
            f"Horario {self.nombrePeriodo}" if self.nombrePeriodo else "Horario General"
        )
        self.estado = "generado"
        self._origen = {}

    @property
    def horaInicio(self):
        return self.jornada.horaInicio if self.jornada else ""

    @property
    def horaFin(self):
        return self.jornada.horaFin if self.jornada else ""

    @property
    def nombreDocente(self):
        return self.docente.nombre if self.docente else ""

    @property
    def nombreAula(self):
        return self.aula.nombre if self.aula else ""

    @property
    def tipoAula(self):
        if self.aula and hasattr(self.aula, "tipo"):
            return self.aula.tipo
        return "teorica"

    @property
    def nombreAsignatura(self):
        if hasattr(self.asignatura, "nombre"):
            return self.asignatura.nombre
        return str(self.asignatura or "")

    @property
    def nombrePeriodo(self):
        if hasattr(self.periodo, "nombre"):
            return self.periodo.nombre
        return str(self.periodo or "")

    @property
    def nombreCurso(self):
        if hasattr(self.curso, "nombre"):
            return self.curso.nombre
        return str(self.curso or "")

    def editar(self, modo=None):
        from Persistencia import GestorAcademico, GestorAula

        GestorAcademico.asegurarCargado()

        if modo is None:
            print("\n¿Qué desea modificar del horario?")
            print("1. Asignatura (cambiar o reordenar con sus horas)")
            print("2. Aula")
            print("3. Día")
            print("0. Volver")
            opcion = input("Ingrese una opción: ").strip()
        else:
            mapa = {"asignatura": "1", "aula": "2", "dia": "3"}
            opcion = mapa.get(str(modo).lower(), str(modo))

        if opcion == "0":
            return False

        copia = self._copiar()
        match opcion:
            case "1":
                print("\n--- Modificar / Reordenar Asignatura ---")
                print("1. Cambiar la asignatura de este bloque")
                print("2. Reordenar (intercambiar asignatura y sus horas con otro bloque)")
                print("0. Volver")
                sub = input("Opción: ").strip()

                if sub == "0":
                    return False
                elif sub == "1":
                    asigs = list(GestorAcademico.asignaturas.values())
                    if not asigs:
                        print("No hay asignaturas registradas en el sistema.")
                        return False
                    print("\nAsignaturas disponibles:")
                    for idx, a in enumerate(asigs, 1):
                        tipo_txt = "Práctica" if a.requierePractica else "Teórica"
                        print(f"  {idx}. {a.nombre} ({tipo_txt})")
                    sel = input("Seleccione el número o nombre de la nueva asignatura: ").strip()
                    asig_inst = (
                        asigs[int(sel) - 1]
                        if sel.isdigit() and 1 <= int(sel) <= len(asigs)
                        else GestorAcademico.buscarAsignatura(sel)
                    )
                    if not asig_inst:
                        print("Asignatura no encontrada.")
                        return False

                    if asig_inst.requierePractica and copia.aula and copia.aula.tipo != "practica":
                        print(
                            f"No se puede asignar: '{asig_inst.nombre}' requiere un aula práctica, "
                            f"pero el aula actual '{copia.aula.nombre}' es teórica. Cambie primero el aula."
                        )
                        return False

                    copia.asignatura = asig_inst

                    # Busca docentes vinculados a la asignatura (en la asignatura o en GestorAcademico.docentes)
                    docentes_asig = list(asig_inst.docentes)
                    if not docentes_asig:
                        docentes_asig = [
                            d for d in GestorAcademico.docentes.values()
                            if any(a.lower() == asig_inst.nombre.lower() for a in d.asignaturas)
                        ]

                    if len(docentes_asig) == 1:
                        copia.docente = docentes_asig[0]
                    elif len(docentes_asig) > 1:
                        print("\nDocentes disponibles para esta asignatura:")
                        for idx, d in enumerate(docentes_asig, 1):
                            print(f"  {idx}. {d.nombre}")
                        sel_d = input("Seleccione el número o nombre del docente: ").strip()
                        d_inst = (
                            docentes_asig[int(sel_d) - 1]
                            if sel_d.isdigit() and 1 <= int(sel_d) <= len(docentes_asig)
                            else GestorAcademico.buscarDocente(sel_d)
                        )
                        if not d_inst:
                            print("Docente no válido.")
                            return False
                        copia.docente = d_inst
                    elif GestorAcademico.docentes:
                        docs_all = list(GestorAcademico.docentes.values())
                        print("\nLa asignatura no tiene docente asignado. Seleccione un docente:")
                        for idx, d in enumerate(docs_all, 1):
                            print(f"  {idx}. {d.nombre}")
                        sel_d = input("Número o nombre del docente: ").strip()
                        d_inst = (
                            docs_all[int(sel_d) - 1]
                            if sel_d.isdigit() and 1 <= int(sel_d) <= len(docs_all)
                            else GestorAcademico.buscarDocente(sel_d)
                        )
                        if not d_inst:
                            print("Docente no válido.")
                            return False
                        copia.docente = d_inst

                    # Si el bloque estaba libre (sin jornada o sin hora), pedir jornada
                    if not copia.jornada or not copia.horaInicio:
                        jornadas_disp = list(asig_inst.jornadas) if asig_inst.jornadas else list(GestorAcademico.jornadas)
                        if not jornadas_disp:
                            print("No hay jornadas académicas registradas en el sistema.")
                            return False
                        print("\nEste día estaba libre. Seleccione una jornada académica:")
                        for idx, j in enumerate(jornadas_disp, 1):
                            print(f"  {idx}. {j}")
                        sel_j = input("Número o rango horario: ").strip()
                        j_inst = (
                            jornadas_disp[int(sel_j) - 1]
                            if sel_j.isdigit() and 1 <= int(sel_j) <= len(jornadas_disp)
                            else GestorAcademico.buscarJornada(sel_j)
                        )
                        if not j_inst:
                            print("Jornada inválida.")
                            return False
                        copia.jornada = j_inst

                    # Si el bloque estaba libre (sin aula), pedir aula
                    if not copia.aula or not copia.nombreAula:
                        aulas_disp = GestorAula.obtenerPracticas() if asig_inst.requierePractica else GestorAula.obtenerTodas()
                        if copia.curso:
                            aulas_disp = [a for a in aulas_disp if a.verificarCapacidad(copia.curso.cantidadEstudiantes)]
                        if not aulas_disp:
                            print("No hay aulas disponibles con capacidad para este curso.")
                            return False
                        print("\nSeleccione un aula para este bloque:")
                        for idx, a in enumerate(aulas_disp, 1):
                            print(f"  {idx}. {a.descripcion()}")
                        sel_a = input("Número o nombre del aula: ").strip()
                        a_inst = (
                            aulas_disp[int(sel_a) - 1]
                            if sel_a.isdigit() and 1 <= int(sel_a) <= len(aulas_disp)
                            else GestorAula.buscarPorNombre(sel_a)
                        )
                        if not a_inst:
                            print("Aula no encontrada.")
                            return False
                        copia.aula = a_inst

                    copia.estado = "editado"

                elif sub == "2":
                    return self._reordenarConOtroBloque()
                else:
                    print("Opción no válida.")
                    return False

            case "2":
                aulas = GestorAula.obtenerTodas()
                if not aulas:
                    print("No hay aulas registradas en el sistema.")
                    return False
                print("\nAulas disponibles:")
                for idx, a in enumerate(aulas, 1):
                    print(f"  {idx}. {a.descripcion()}")
                sel = input("Seleccione el número o nombre de la nueva aula: ").strip()
                aula_inst = (
                    aulas[int(sel) - 1]
                    if sel.isdigit() and 1 <= int(sel) <= len(aulas)
                    else GestorAula.buscarPorNombre(sel)
                )
                if not aula_inst:
                    print("El aula seleccionada no existe en el sistema.")
                    return False
                if (
                    hasattr(copia.asignatura, "requierePractica")
                    and copia.asignatura.requierePractica
                    and aula_inst.tipo != "practica"
                ):
                    print(
                        f"No se puede asignar: '{copia.nombreAsignatura}' requiere un aula práctica."
                    )
                    return False
                if copia.curso and not aula_inst.verificarCapacidad(copia.curso.cantidadEstudiantes):
                    print(
                        f"No se puede asignar: el aula '{aula_inst.nombre}' no tiene capacidad suficiente para "
                        f"{copia.curso.cantidadEstudiantes} estudiantes."
                    )
                    return False
                copia.aula = aula_inst

            case "3":
                print("\nDías disponibles:")
                for idx, d in enumerate(self.DIAS, 1):
                    print(f"  {idx}. {d}")
                sel = input("Seleccione el número o nombre del nuevo día: ").strip()
                if sel.isdigit() and 1 <= int(sel) <= len(self.DIAS):
                    dia = self.DIAS[int(sel) - 1]
                else:
                    dia = self._normalizarDia(sel)
                if dia is None:
                    print("Día no válido.")
                    return False
                if dia == self.dia:
                    print("El bloque ya se encuentra en ese día.")
                    return False
                copia.dia = dia

            case _:
                print("No se ingresó una respuesta esperada.")
                return False

        # Validación de cruces con mensajes detallados antes de guardar
        if copia.estado != "libre" and copia.hayCruce():
            print("No se guardaron los cambios debido al cruce detectado.")
            return False

        # Si se cambió de día y en el día destino había un bloque 'libre' del mismo horario/curso, intercambia sus días
        if opcion == "3":
            datos = self._leerArchivo()
            info = datos.get(self.coordinador, {})
            for item in info.get("horarios", {}).get(copia.dia, []):
                item_nom = item.get("nombreHorario") or (
                    f"Horario {item.get('periodo')}" if item.get("periodo") else "Horario General"
                )
                if (
                    item.get("estado") == "libre"
                    and item_nom == self.nombreHorario
                    and item.get("curso", "") == self.nombreCurso
                ):
                    libre_obj = Horario.desdeDiccionario(item, self.coordinador, copia.dia)
                    libre_obj.dia = self.dia
                    libre_obj._guardar(diaAnterior=copia.dia)
                    break

        diaAnterior = self.dia
        self.__dict__.update(copia.__dict__)
        if self.estado != "libre" or self.nombreAsignatura:
            self.estado = "editado"
        self._guardar(diaAnterior)
        print("Se realizaron los cambios correctamente.")
        return True

    def _reordenarConOtroBloque(self):
        datos = self._leerArchivo()
        info = datos.get(self.coordinador, {})
        otros = []
        for dia in self.DIAS:
            for item in info.get("horarios", {}).get(dia, []):
                if str(item["id"]) == self.id:
                    continue
                item_nom = item.get("nombreHorario") or (
                    f"Horario {item.get('periodo')}" if item.get("periodo") else "Horario General"
                )
                if self.nombreHorario and item_nom != self.nombreHorario:
                    continue
                otros.append(Horario.desdeDiccionario(item, self.coordinador, dia))

        if not otros:
            print("No hay otros bloques de horario disponibles para reordenar.")
            return False

        otros.sort(key=lambda o: (o.nombreCurso, self.DIAS.index(o.dia) if o.dia in self.DIAS else 99, o.horaInicio))
        print("\nBloques disponibles para intercambiar:")
        for o in otros:
            o.visualizar()

        id_otro = input("Ingrese el ID del bloque con el que desea reordenar: ").strip()
        otro = next((o for o in otros if o.id == id_otro), None)
        if not otro:
            print("No se encontró ese bloque en la lista.")
            return False

        copia_self = self._copiar()
        copia_otro = otro._copiar()

        # Si uno es libre y el otro tiene clase, la clase pasa al día del bloque libre conservando sus horas
        if copia_self.estado != "libre" and copia_otro.estado == "libre":
            copia_self.dia, copia_otro.dia = otro.dia, self.dia
        elif copia_self.estado == "libre" and copia_otro.estado != "libre":
            copia_self.dia, copia_otro.dia = otro.dia, self.dia
        else:
            copia_self.dia, copia_otro.dia = otro.dia, self.dia
            copia_self.jornada, copia_otro.jornada = otro.jornada, self.jornada

        excluir = {self.id, otro.id}
        if (copia_self.estado != "libre" and copia_self.hayCruce(excluirIds=excluir)) or (
            copia_otro.estado != "libre" and copia_otro.hayCruce(excluirIds=excluir)
        ):
            print("No se pudo reordenar porque genera un cruce de docente, aula o curso.")
            return False

        dia_self_ant = self.dia
        dia_otro_ant = otro.dia

        self.__dict__.update(copia_self.__dict__)
        if self.estado != "libre":
            self.estado = "editado"
        self._guardar(dia_self_ant)

        otro.__dict__.update(copia_otro.__dict__)
        if otro.estado != "libre":
            otro.estado = "editado"
        otro._guardar(dia_otro_ant)

        print(f"Bloques [{self.id}] y [{otro.id}] reordenados correctamente.")
        return True

    def visualizar(self, incluir_dia=True):
        curso_txt = self.nombreCurso or f"{self.carrera}, {self.semestre} {self.paralelo}"
        dia_txt = f"{self.dia} " if incluir_dia else ""
        if self.estado == "libre" or not self.nombreAsignatura:
            print(f"  {self.nombreHorario}, id:{self.id} | {dia_txt}(Sin clases) | Curso: {curso_txt} | libre")
            return
        tipo_txt = "Práctica" if self.tipoAula == "practica" else "Teórica"
        extra_aula = ""
        if self.aula and hasattr(self.aula, "cantidadEquipos"):
            extra_aula = f" ({self.aula.cantidadEquipos} eq.)"
        print(
            f"  {self.nombreHorario}, id:{self.id} | {dia_txt}{self.horaInicio}-{self.horaFin} | {self.nombreAsignatura} "
            f"| Docente: {self.nombreDocente} | Aula [{tipo_txt}]: {self.nombreAula or 'sin asignar'}{extra_aula} "
            f"| Curso: {curso_txt} | {self.estado}"
        )

    # ------------------------------------------------------------------
    # Operaciones sin consola (las usa la interfaz gráfica).
    # Aplican las mismas reglas de editar(), pero devuelven (exito, mensaje).
    # ------------------------------------------------------------------

    @property
    def esLibre(self):
        return self.estado == "libre" or not self.nombreAsignatura

    def _aplicarCambios(self, copia):
        if copia.estado != "libre":
            mensaje = copia.detectarCruce()
            if mensaje:
                return False, f"{mensaje}\nNo se guardaron los cambios debido al cruce detectado."

        diaAnterior = self.dia
        self.__dict__.update(copia.__dict__)
        if self.estado != "libre" or self.nombreAsignatura:
            self.estado = "editado"
        self._guardar(diaAnterior)
        return True, "Se realizaron los cambios correctamente."

    def cambiarAsignatura(self, asignatura, docente=None, jornada=None, aula=None):
        copia = self._copiar()

        if asignatura.requierePractica and copia.aula and copia.aula.tipo != "practica":
            return False, (
                f"No se puede asignar: '{asignatura.nombre}' requiere un aula práctica, "
                f"pero el aula actual '{copia.aula.nombre}' es teórica. Cambie primero el aula."
            )

        if docente is None:
            return False, "Seleccione un docente para la asignatura."

        copia.asignatura = asignatura
        copia.docente = docente

        # Si el bloque estaba libre (sin jornada), hay que elegir una jornada
        if not copia.jornada or not copia.horaInicio:
            if jornada is None:
                return False, "Seleccione una jornada académica."
            copia.jornada = jornada

        # Si el bloque estaba libre (sin aula), hay que elegir un aula
        if not copia.aula or not copia.nombreAula:
            if aula is None:
                return False, "Seleccione un aula para este bloque."
            if asignatura.requierePractica and aula.tipo != "practica":
                return False, f"'{asignatura.nombre}' requiere un aula práctica."
            if copia.curso and not aula.verificarCapacidad(copia.curso.cantidadEstudiantes):
                return False, (
                    f"El aula '{aula.nombre}' no tiene capacidad suficiente para "
                    f"{copia.curso.cantidadEstudiantes} estudiantes."
                )
            copia.aula = aula

        copia.estado = "editado"
        return self._aplicarCambios(copia)

    def cambiarAula(self, aula):
        if self.esLibre:
            return False, "Este día no tiene clases. Use 'Cambiar asignatura' para asignar una."

        if (
            hasattr(self.asignatura, "requierePractica")
            and self.asignatura.requierePractica
            and aula.tipo != "practica"
        ):
            return False, f"No se puede asignar: '{self.nombreAsignatura}' requiere un aula práctica."

        if self.curso and not aula.verificarCapacidad(self.curso.cantidadEstudiantes):
            return False, (
                f"No se puede asignar: el aula '{aula.nombre}' no tiene capacidad suficiente para "
                f"{self.curso.cantidadEstudiantes} estudiantes."
            )

        copia = self._copiar()
        copia.aula = aula
        return self._aplicarCambios(copia)

    def cambiarDia(self, dia):
        if self.esLibre:
            return False, "Este día no tiene clases. Use 'Reordenar' para mover una clase a este día."

        nuevoDia = self._normalizarDia(dia) if dia else None
        if nuevoDia is None:
            return False, "Día no válido."
        if nuevoDia == self.dia:
            return False, "El bloque ya se encuentra en ese día."

        copia = self._copiar()
        copia.dia = nuevoDia

        mensaje = copia.detectarCruce()
        if mensaje:
            return False, f"{mensaje}\nNo se guardaron los cambios debido al cruce detectado."

        # Si en el día destino había un bloque 'libre' del mismo horario/curso, intercambia sus días
        datos = self._leerArchivo()
        info = datos.get(self.coordinador, {})
        for item in info.get("horarios", {}).get(copia.dia, []):
            item_nom = item.get("nombreHorario") or (
                f"Horario {item.get('periodo')}" if item.get("periodo") else "Horario General"
            )
            if (
                item.get("estado") == "libre"
                and item_nom == self.nombreHorario
                and item.get("curso", "") == self.nombreCurso
            ):
                libre_obj = Horario.desdeDiccionario(item, self.coordinador, copia.dia)
                libre_obj.dia = self.dia
                libre_obj._guardar(diaAnterior=copia.dia)
                break

        diaAnterior = self.dia
        self.__dict__.update(copia.__dict__)
        self.estado = "editado"
        self._guardar(diaAnterior)
        return True, "Se realizaron los cambios correctamente."

    def reordenarCon(self, otro):
        if otro is None or otro.id == self.id:
            return False, "Seleccione otro bloque para reordenar."

        copia_self = self._copiar()
        copia_otro = otro._copiar()

        # Si uno es libre y el otro tiene clase, la clase pasa al día del bloque libre conservando sus horas
        if copia_self.estado != "libre" and copia_otro.estado == "libre":
            copia_self.dia, copia_otro.dia = otro.dia, self.dia
        elif copia_self.estado == "libre" and copia_otro.estado != "libre":
            copia_self.dia, copia_otro.dia = otro.dia, self.dia
        else:
            copia_self.dia, copia_otro.dia = otro.dia, self.dia
            copia_self.jornada, copia_otro.jornada = otro.jornada, self.jornada

        excluir = {self.id, otro.id}
        for copia in (copia_self, copia_otro):
            if copia.estado != "libre":
                mensaje = copia.detectarCruce(excluirIds=excluir)
                if mensaje:
                    return False, (
                        f"{mensaje}\nNo se pudo reordenar porque genera un cruce de docente, aula o curso."
                    )

        dia_self_ant = self.dia
        dia_otro_ant = otro.dia

        self.__dict__.update(copia_self.__dict__)
        if self.estado != "libre":
            self.estado = "editado"
        self._guardar(dia_self_ant)

        otro.__dict__.update(copia_otro.__dict__)
        if otro.estado != "libre":
            otro.estado = "editado"
        otro._guardar(dia_otro_ant)

        return True, f"Bloques [{self.id}] y [{otro.id}] reordenados correctamente."

    def borrar(self):
        datos = self._leerArchivo()
        info = datos.get(self.coordinador, {"horarios": {}, "eliminados": []})
        lista = info["horarios"].get(self.dia, [])
        info["horarios"][self.dia] = [h for h in lista if str(h["id"]) != self.id]
        info["eliminados"].append({**self.aDiccionario(), "_dia_original": self.dia})
        datos[self.coordinador] = info
        self._escribirArchivo(datos)
        print("Se eliminó el horario correctamente.")

    def detectarCruce(self, excluirIds=None):
        """Devuelve el mensaje del primer cruce detectado, o None si no hay ninguno."""
        if self.estado == "libre" or not self.horaInicio or not self.horaFin:
            return None
        inicio = self._aMinutos(self.horaInicio)
        fin = self._aMinutos(self.horaFin)
        if inicio < 0 or fin < 0:
            return None
        datos = self._leerArchivo()
        excluidos = {str(i) for i in excluirIds} if excluirIds else {self.id}

        for coord, info in datos.items():
            for h in info.get("horarios", {}).get(self.dia, []):
                if coord == self.coordinador and str(h["id"]) in excluidos:
                    continue
                if h.get("estado") == "libre" or not h.get("horaInicio") or not h.get("horaFin"):
                    continue
                if self.nombrePeriodo and h.get("periodo") and h.get("periodo") != self.nombrePeriodo:
                    continue

                asig_existente = h.get("asignatura", h.get("materia", ""))
                curso_existente = h.get("curso") or f"{h.get('carrera', '')} {h.get('semestre', h.get('nivel', ''))} {h.get('paralelo', '')}".strip()
                mismo_curso = (
                    coord == self.coordinador
                    and h.get("carrera") == self.carrera
                    and str(h.get("semestre", h.get("nivel", ""))) == str(self.semestre)
                    and h.get("paralelo") == self.paralelo
                )

                # Evita repetir la misma asignatura dos veces el mismo día en el mismo curso
                if mismo_curso and self.nombreAsignatura and asig_existente.lower() == self.nombreAsignatura.lower():
                    return (
                        f"[CRUCE DETECTADO] El curso '{curso_existente}' ya tiene '{asig_existente}' "
                        f"el día {self.dia} ({h['horaInicio']}-{h['horaFin']}, ID:{h['id']})."
                    )

                if not (inicio < self._aMinutos(h["horaFin"]) and self._aMinutos(h["horaInicio"]) < fin):
                    continue

                if self.nombreDocente and h.get("docente") == self.nombreDocente:
                    return (
                        f"[CRUCE DE DOCENTE] {h['docente']} ya dicta '{asig_existente}' "
                        f"el {self.dia} de {h['horaInicio']} a {h['horaFin']} en '{curso_existente}' (ID:{h['id']})."
                    )

                if self.nombreAula and h.get("aula") == self.nombreAula:
                    return (
                        f"[CRUCE DE AULA] El aula '{h['aula']}' ya está ocupada el {self.dia} "
                        f"de {h['horaInicio']} a {h['horaFin']} por '{curso_existente}' con '{asig_existente}' (ID:{h['id']})."
                    )

                if mismo_curso:
                    return (
                        f"[CRUCE DE CURSO] '{curso_existente}' ya tiene clase de '{asig_existente}' "
                        f"el {self.dia} de {h['horaInicio']} a {h['horaFin']} (ID:{h['id']})."
                    )
        return None

    def hayCruce(self, excluirIds=None):
        mensaje = self.detectarCruce(excluirIds)
        if mensaje:
            print(f"\n{mensaje}")
            return True
        return False

    def aDiccionario(self):
        datos = dict(self._origen)
        claveAsignatura = "materia" if "materia" in datos else "asignatura"
        datos.update({
            "id": self.id,
            "nombreHorario": self.nombreHorario,
            "periodo": self.nombrePeriodo,
            "curso": self.nombreCurso,
            "carrera": self.carrera,
            claveAsignatura: self.nombreAsignatura,
            "docente": self.nombreDocente,
            "aula": self.nombreAula,
            "tipoAula": self.tipoAula,
            "semestre": self.semestre,
            "nivel": self.semestre,
            "paralelo": self.paralelo,
            "horaInicio": self.horaInicio,
            "horaFin": self.horaFin,
            "estado": self.estado,
        })
        return datos

    @staticmethod
    def desdeDiccionario(d, coordinador, dia):
        from Persistencia import GestorAcademico, GestorAula

        nombre_asig = d.get("asignatura", d.get("materia", ""))
        semestre = d.get("semestre", d.get("nivel", ""))
        aulaNombre = d.get("aula", "")
        periodoNombre = d.get("periodo", "")
        cursoNombre = d.get("curso", "")
        nombreHorario = d.get("nombreHorario") or (
            f"Horario {periodoNombre}" if periodoNombre else "Horario General"
        )

        if d.get("horaInicio") and d.get("horaFin"):
            jornada = JornadaAcademica.JornadaAcademica(f"{d['horaInicio']}-{d['horaFin']}")
        else:
            jornada = None

        docente = GestorAcademico.buscarDocente(d.get("docente", "")) if d.get("docente") else None
        if not docente:
            docente = Docente.Docente(d.get("docente", ""), [nombre_asig] if nombre_asig else [])

        aula = GestorAula.buscarPorNombre(aulaNombre) if aulaNombre else None
        if not aula and aulaNombre:
            aula = Aula.Aula(aulaNombre, 0, 0)

        asignatura_obj = GestorAcademico.buscarAsignatura(nombre_asig) if nombre_asig else None
        asignatura = asignatura_obj if asignatura_obj else nombre_asig

        periodo_obj = GestorAcademico.buscarPeriodo(periodoNombre) if periodoNombre else None
        periodo = periodo_obj if periodo_obj else periodoNombre

        curso_obj = GestorAcademico.buscarCurso(cursoNombre) if cursoNombre else None

        h = Horario(
            d["id"],
            coordinador,
            d.get("carrera", "Software"),
            asignatura,
            semestre,
            d.get("paralelo", "A"),
            dia,
            jornada,
            docente,
            aula,
            periodo=periodo,
            curso=curso_obj,
            nombreHorario=nombreHorario,
        )
        h.estado = d.get("estado", "generado")
        h._origen = dict(d)
        return h

    @staticmethod
    def buscar(coordinador, idHorario):
        info = Horario._leerArchivo().get(coordinador, {})
        for dia, lista in info.get("horarios", {}).items():
            for d in lista:
                if str(d["id"]) == str(idHorario):
                    return Horario.desdeDiccionario(d, coordinador, dia)
        return None

    def _guardar(self, diaAnterior=None):
        datos = self._leerArchivo()
        info = datos.setdefault(self.coordinador, {"horarios": {}, "eliminados": []})
        if diaAnterior:
            info["horarios"][diaAnterior] = [
                h for h in info["horarios"].get(diaAnterior, []) if str(h["id"]) != self.id
            ]
        lista = info["horarios"].setdefault(self.dia, [])
        for i, h in enumerate(lista):
            if str(h["id"]) == self.id:
                lista[i] = self.aDiccionario()
                break
        else:
            lista.append(self.aDiccionario())
        self._escribirArchivo(datos)

    @staticmethod
    def _leerArchivo():
        try:
            with open(Horario.RUTA, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    @staticmethod
    def _escribirArchivo(datos):
        os.makedirs(os.path.dirname(Horario.RUTA), exist_ok=True)
        with open(Horario.RUTA, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)

    def _copiar(self):
        copia = Horario(
            self.id,
            self.coordinador,
            self.carrera,
            self.asignatura,
            self.semestre,
            self.paralelo,
            self.dia,
            self.jornada,
            self.docente,
            self.aula,
            periodo=self.periodo,
            curso=self.curso,
            nombreHorario=self.nombreHorario,
        )
        copia.estado = self.estado
        copia._origen = dict(self._origen)
        return copia

    @staticmethod
    def _aMinutos(hora):
        if not hora or ":" not in str(hora):
            return -1
        h, m = str(hora).split(":")
        return int(h) * 60 + int(m)

    @staticmethod
    def _normalizarDia(dia):
        quitar = str.maketrans("áéíóú", "aeiou")
        for d in Horario.DIAS:
            if d.lower().translate(quitar) == dia.lower().translate(quitar):
                return d
        return None

    @staticmethod
    def _pedirHora(mensaje):
        while True:
            hora = input(mensaje).strip()
            try:
                datetime.strptime(hora, "%H:%M")
                return hora
            except ValueError:
                print("Hora no válida, use el formato HH:MM")
