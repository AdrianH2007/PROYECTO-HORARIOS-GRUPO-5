import json
import os
from datetime import datetime

from Clases.Eventos import Eventos


RUTA_BASE = os.path.dirname(os.path.abspath(__file__))
RUTA_DATOS = os.path.join(RUTA_BASE, "Datos")


class GestorUsuario:
    usuario_admin = {}
    usuario_coord = {}
    RUTA_ARCHIVO = os.path.join(RUTA_DATOS, "cuentasUsuario.json")
    admin_inicializado = False

    @staticmethod
    def cargarInstancias():
        from Clases.Administrador import Administrador
        from Clases.coordinador import CoordinadorAcademico

        cuentas = GestorUsuario.cargarCuentasJson()
        GestorUsuario.usuario_admin.clear()
        GestorUsuario.usuario_coord.clear()

        for id_str, datos in cuentas.get("administrador", {}).items():
            admin = Administrador(datos["usuario"], datos["contrasena"])
            admin.estado = datos.get("estado", "Activo")
            GestorUsuario.usuario_admin[int(id_str)] = admin

        for id_str, datos in cuentas.get("coordinador", {}).items():
            coord = CoordinadorAcademico(datos["usuario"], datos["contrasena"])
            coord.estado = datos.get("estado", "Activo")
            GestorUsuario.usuario_coord[int(id_str)] = coord

    @staticmethod
    def cargarCuentasJson():
        os.makedirs(RUTA_DATOS, exist_ok=True)
        try:
            with open(GestorUsuario.RUTA_ARCHIVO, "r", encoding="utf-8") as f:
                cuentas = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            cuentas = {"coordinador": {}, "administrador": {}}

        if not isinstance(cuentas, dict):
            cuentas = {"coordinador": {}, "administrador": {}}
        cuentas.setdefault("coordinador", {})
        cuentas.setdefault("administrador", {})

        # Si no hay ningún administrador registrado, crea una cuenta inicial para poder acceder al sistema
        if not cuentas["administrador"]:
            cuentas["administrador"]["1"] = {
                "usuario": "admin",
                "contrasena": "admin123",
                "estado": "Activo",
            }
            GestorUsuario.admin_inicializado = True
            GestorUsuario.guardarCuentasJson(cuentas)

        return cuentas

    @staticmethod
    def guardarCuentasJson(cuentas):
        os.makedirs(RUTA_DATOS, exist_ok=True)
        with open(GestorUsuario.RUTA_ARCHIVO, "w", encoding="utf-8") as f:
            json.dump(cuentas, f, indent=4, ensure_ascii=False)

    @staticmethod
    def autenticar(nombre_usuario, contrasena):
        if not GestorUsuario.usuario_admin and not GestorUsuario.usuario_coord:
            GestorUsuario.cargarInstancias()

        objetivo = str(nombre_usuario).strip()
        for admin in GestorUsuario.usuario_admin.values():
            if admin.nombreUsuario == objetivo:
                return admin if admin.iniciarSesion(contrasena) else None

        for coord in GestorUsuario.usuario_coord.values():
            if coord.nombreUsuario == objetivo:
                return coord if coord.iniciarSesion(contrasena) else None

        print("Usuario no encontrado.")
        return None

    @staticmethod
    def verificarExistencia(dato, comparador, opcionEliminar=0):
        cuentas = GestorUsuario.cargarCuentasJson()
        if opcionEliminar == 0:
            cuentas_admin = cuentas.get("administrador", {})
            id_max = 0
            for usuarios_guardados in cuentas_admin:
                if int(usuarios_guardados) > id_max:
                    id_max = int(usuarios_guardados)
                if cuentas_admin[usuarios_guardados].get(comparador) == dato:
                    return False, None

            cuentas_coord = cuentas.get("coordinador", {})
            for usuarios_guardados in cuentas_coord:
                if int(usuarios_guardados) > id_max:
                    id_max = int(usuarios_guardados)
                if cuentas_coord[usuarios_guardados].get(comparador) == dato:
                    return False, None
            return True, id_max + 1
        else:
            cuentas_admin = cuentas.get("administrador", {})
            for usuarios_guardados in cuentas_admin:
                if cuentas_admin[usuarios_guardados].get(comparador) == dato:
                    return True, int(usuarios_guardados)
            cuentas_coord = cuentas.get("coordinador", {})
            for usuarios_guardados in cuentas_coord:
                if cuentas_coord[usuarios_guardados].get(comparador) == dato:
                    return True, int(usuarios_guardados)
            return False, None


class GestorAula:
    aulas_teoricas = {}
    aulas_practicas = {}

    RUTA_DATOS = RUTA_DATOS
    RUTA_ARCHIVO = os.path.join(RUTA_DATOS, "Aulas.json")

    @staticmethod
    def cargarInstancias():
        from Clases.Aula import Aula
        from Clases.AulaPractica import AulaPractica

        aulas = GestorAula.cargarAulaJson()
        GestorAula.aulas_teoricas.clear()
        GestorAula.aulas_practicas.clear()

        for id_str, datos in aulas.get("teorica", {}).items():
            GestorAula.aulas_teoricas[int(id_str)] = Aula(
                datos["nombre"],
                datos["mesas"],
                datos["sillas"],
                estado=datos.get("estado", "Valida"),
                id_aula=int(id_str),
            )

        for id_str, datos in aulas.get("practica", {}).items():
            equipos = datos.get("equipos", 0)
            if isinstance(equipos, list):
                equipos = len(equipos)
            GestorAula.aulas_practicas[int(id_str)] = AulaPractica(
                datos["nombre"],
                datos["mesas"],
                datos["sillas"],
                equipos,
                estado=datos.get("estado", "Valida"),
                id_aula=int(id_str),
            )

    @staticmethod
    def obtenerTodas():
        if not GestorAula.aulas_teoricas and not GestorAula.aulas_practicas:
            GestorAula.cargarInstancias()
        return list(GestorAula.aulas_teoricas.values()) + list(GestorAula.aulas_practicas.values())

    @staticmethod
    def obtenerTeoricas():
        if not GestorAula.aulas_teoricas and not GestorAula.aulas_practicas:
            GestorAula.cargarInstancias()
        return list(GestorAula.aulas_teoricas.values())

    @staticmethod
    def obtenerPracticas():
        if not GestorAula.aulas_teoricas and not GestorAula.aulas_practicas:
            GestorAula.cargarInstancias()
        return list(GestorAula.aulas_practicas.values())

    @staticmethod
    def buscarPorNombre(nombre):
        objetivo = str(nombre).strip().lower()
        for aula in GestorAula.obtenerTodas():
            if aula.nombre.strip().lower() == objetivo:
                return aula
        return None

    @staticmethod
    def cargarAulaJson():
        try:
            with open(GestorAula.RUTA_ARCHIVO, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
            if not isinstance(datos, dict):
                return {"teorica": {}, "practica": {}}
            datos.setdefault("teorica", {})
            datos.setdefault("practica", {})
            return datos
        except (FileNotFoundError, json.JSONDecodeError):
            return {"teorica": {}, "practica": {}}

    @staticmethod
    def guardarAulaJson(aulas):
        try:
            os.makedirs(GestorAula.RUTA_DATOS, exist_ok=True)
            with open(GestorAula.RUTA_ARCHIVO, "w", encoding="utf-8") as archivo:
                json.dump(aulas, archivo, indent=4, ensure_ascii=False)
            return True
        except OSError as error:
            print(f"Error al guardar las aulas: {error}")
            return False

    @staticmethod
    def guardarInstancias():
        datos = {"teorica": {}, "practica": {}}
        for id_aula, aula in GestorAula.aulas_teoricas.items():
            datos["teorica"][str(id_aula)] = aula.aDiccionario()
        for id_aula, aula in GestorAula.aulas_practicas.items():
            datos["practica"][str(id_aula)] = aula.aDiccionario()
        return GestorAula.guardarAulaJson(datos)

    @staticmethod
    def registrarAula(tipo, nombre, mesas, sillas, equipos=None):
        tipo = str(tipo).strip().lower()
        nombre = str(nombre).strip()

        if tipo not in ("teorica", "practica"):
            print("El tipo debe ser 'teorica' o 'practica'.")
            return False
        if not nombre:
            print("El nombre del aula es obligatorio.")
            return False
        if not isinstance(mesas, int) or mesas <= 0:
            print("La cantidad de mesas debe ser un entero positivo.")
            return False
        if not isinstance(sillas, int) or sillas <= 0:
            print("La cantidad de sillas debe ser un entero positivo.")
            return False
        if tipo == "practica":
            if isinstance(equipos, list):
                equipos = len(equipos)
            if not isinstance(equipos, int) or equipos <= 0:
                print("Debe ingresar una cantidad positiva de equipos para el aula práctica.")
                return False

        if GestorAula.buscarPorNombre(nombre):
            print("Ya existe un aula registrada con ese nombre.")
            return False

        aulas = GestorAula.cargarAulaJson()
        id_maximo = 0
        for categoria in ("teorica", "practica"):
            for id_aula in aulas[categoria]:
                if str(id_aula).isdigit():
                    id_maximo = max(id_maximo, int(id_aula))

        nueva_aula = {
            "nombre": nombre,
            "mesas": mesas,
            "sillas": sillas,
            "estado": "Valida",
        }
        if tipo == "practica":
            nueva_aula["equipos"] = equipos

        aulas[tipo][str(id_maximo + 1)] = nueva_aula
        if not GestorAula.guardarAulaJson(aulas):
            return False

        GestorAula.cargarInstancias()
        Eventos.notificar("Registrar aula", f"{nombre} ({tipo})")
        return True

    @staticmethod
    def editarAula(nombre, nombre_nuevo=None, mesas=None, sillas=None, equipos=None):
        GestorAula.obtenerTodas()
        aula = GestorAula.buscarPorNombre(nombre)
        if not aula:
            print("El aula que busca no existe.")
            return False

        if nombre_nuevo is not None:
            nombre_nuevo = nombre_nuevo.strip()
            if not nombre_nuevo:
                print("El nombre no puede estar vacío.")
                return False
            otra = GestorAula.buscarPorNombre(nombre_nuevo)
            if otra and otra is not aula:
                print("Ya existe otra aula con ese nombre.")
                return False
            aula.nombre = nombre_nuevo

        if mesas is not None:
            if int(mesas) <= 0:
                print("Las mesas deben ser mayores a 0.")
                return False
            aula.cantidadMesas = int(mesas)

        if sillas is not None:
            if int(sillas) <= 0:
                print("Las sillas deben ser mayores a 0.")
                return False
            aula.cantidadSillas = int(sillas)

        if equipos is not None:
            if aula.tipo != "practica":
                print("Esta aula no es práctica.")
                return False
            if int(equipos) <= 0:
                print("Los equipos deben ser mayores a 0.")
                return False
            aula.cantidadEquipos = int(equipos)

        if GestorAula.guardarInstancias():
            Eventos.notificar("Editar aula", f"{aula.nombre} ({aula.tipo})")
            return True
        return False

    @staticmethod
    def eliminarAula(nombre):
        GestorAula.obtenerTodas()
        aula = GestorAula.buscarPorNombre(nombre)
        if not aula:
            print("El aula que busca no existe en el sistema.")
            return False

        try:
            with open(GestorHorario.RUTA_ARCHIVO, "r", encoding="utf-8") as f:
                horarios = json.load(f)
            for coord in horarios.values():
                for dia_lista in coord.get("horarios", {}).values():
                    for h in dia_lista:
                        if str(h.get("aula", "")).strip().lower() == aula.nombre.lower():
                            print("No se puede eliminar el aula porque está asignada en un horario activo.")
                            return False
        except (FileNotFoundError, json.JSONDecodeError):
            pass

        if aula.tipo == "teorica":
            GestorAula.aulas_teoricas.pop(aula.id, None)
        else:
            GestorAula.aulas_practicas.pop(aula.id, None)

        if GestorAula.guardarInstancias():
            Eventos.notificar("Eliminar aula", f"{aula.nombre} ({aula.tipo})")
            return True
        return False

class GestorAcademico:
    periodos = {}
    asignaturas = {}
    cursos = {}
    docentes = {}
    carreras= {}
    jornadas = []

    RUTA_PERIODOS = os.path.join(RUTA_DATOS, "Periodos.json")
    RUTA_ASIGNATURAS = os.path.join(RUTA_DATOS, "Asignaturas.json")
    RUTA_CURSOS = os.path.join(RUTA_DATOS, "Cursos.json")
    RUTA_DOCENTES = os.path.join(RUTA_DATOS, "Docentes.json")
    RUTA_JORNADAS = os.path.join(RUTA_DATOS, "Jornadas.json")
    RUTA_CARRERAS = os.path.join(RUTA_DATOS, "carreras.json")
    
    _cargado = False
    _cargando = False

    @staticmethod
    def _leer_json(ruta, defecto):
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return defecto

    @staticmethod
    def _escribir_json(ruta, datos):
        os.makedirs(RUTA_DATOS, exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)

    @staticmethod
    def cargarInstancias(forzar=False):
        if GestorAcademico._cargando:
            return
        if GestorAcademico._cargado and not forzar:
            return
        GestorAcademico._cargando = True
        try:
            GestorAcademico._cargarInstanciasInterno()
            GestorAcademico._cargado = True
        finally:
            GestorAcademico._cargando = False

    @staticmethod
    def _cargarInstanciasInterno():

        from Clases.asignaturas import Asignatura
        from Clases.Cursos import Curso
        from Clases.Docente import Docente
        from Clases.JornadaAcademica import JornadaAcademica
        from Clases.periodo import Periodo

        GestorAcademico.periodos.clear()
        GestorAcademico.asignaturas.clear()
        GestorAcademico.cursos.clear()
        GestorAcademico.docentes.clear()
        GestorAcademico.jornadas.clear()
        GestorAcademico.carreras.clear()

        # 1. Jornadas Académicas
        if not os.path.exists(GestorAcademico.RUTA_JORNADAS):
            jornadas_default = [
                JornadaAcademica("07:00-09:00", "Matutina"),
                JornadaAcademica("09:00-11:00", "Matutina"),
                JornadaAcademica("11:00-13:00", "Matutina"),
                JornadaAcademica("13:00-15:00", "Vespertina"),
                JornadaAcademica("15:00-17:00", "Vespertina"),
                JornadaAcademica("17:00-19:00", "Vespertina"),
            ]
            GestorAcademico.jornadas.extend(jornadas_default)
            GestorAcademico.guardarJornadas()
        else:
            for d in GestorAcademico._leer_json(GestorAcademico.RUTA_JORNADAS, []):
                j = JornadaAcademica.desdeDiccionario(d)
                if j.horaClase:
                    GestorAcademico.jornadas.append(j)

        # 2. Asignaturas
        raw_asigs = GestorAcademico._leer_json(GestorAcademico.RUTA_ASIGNATURAS, [])
        for d in raw_asigs:
            asig = Asignatura.desdeDiccionario(d)
            if not asig.nombre:
                continue
            for hora_j in d.get("Jornadas", []):
                j_inst = GestorAcademico.buscarJornada(hora_j)
                if j_inst:
                    asig.agruparJornada(j_inst)
            GestorAcademico.asignaturas[asig.nombre] = asig

        # 3. Docentes (si no existe Docentes.json, se inicializan vínculos base para las asignaturas existentes)
        if not os.path.exists(GestorAcademico.RUTA_DOCENTES):
            semillas_docentes = [
                ("Ing. Carlos Mendoza", ["Estructura de Datos", "Sistemas Operativos"]),
                ("Ing. Marco Vera", ["Redes de Computadoras"]),
                ("Dra. Carmen Cedeño", ["Catedra Alfaro"]),
                ("Dra. Ana López", ["Base de datos"]),
                ("Ing. José Pérez", ["Programación Orientada a Objetos", "Modelado orientado a objetos"]),
                ("Lic. Roberto Gómez", ["Matemáticas Discretas"]),
            ]
            for nombre_doc, lista_asig in semillas_docentes:
                doc = Docente(nombre_doc)
                GestorAcademico.docentes[doc.nombre] = doc
                for nombre_a in lista_asig:
                    asig_obj = GestorAcademico.buscarAsignatura(nombre_a)
                    if asig_obj:
                        doc.impartirAsignatura(asig_obj)
            GestorAcademico.guardarDocentes()
        else:
            for d in GestorAcademico._leer_json(GestorAcademico.RUTA_DOCENTES, []):
                doc = Docente(d.get("nombre", ""))
                if not doc.nombre:
                    continue
                GestorAcademico.docentes[doc.nombre] = doc
                for nombre_a in d.get("asignaturas", []):
                    asig_obj = GestorAcademico.buscarAsignatura(nombre_a)
                    if asig_obj:
                        doc.impartirAsignatura(asig_obj)

        # 4. Cursos (si no existe Cursos.json, se inicializan cursos base compatibles con las aulas existentes)
        if not os.path.exists(GestorAcademico.RUTA_CURSOS):
            semillas_cursos = [
                Curso("Software 3ro A", 16, "3", paralelo="A", carrera="Software"),
                Curso("Software 3ro B", 18, "3", paralelo="B", carrera="Software"),
            ]
            for curso in semillas_cursos:
                GestorAcademico.cursos[curso.nombre] = curso
                for nombre_a in ("Redes de Computadoras", "Catedra Alfaro", "Estructura de Datos"):
                    asig_obj = GestorAcademico.buscarAsignatura(nombre_a)
                    if asig_obj:
                        curso.asignarCurso(asig_obj, silencioso=True)
            GestorAcademico.guardarCursos()
        else:
            for d in GestorAcademico._leer_json(GestorAcademico.RUTA_CURSOS, []):
                curso = Curso(
                    d.get("nombre", ""),
                    d.get("cantidadEstudiantes", 20),
                    d.get("nivel", "1"),
                    paralelo=d.get("paralelo", "A"),
                    carrera=d.get("carrera", "Software"),
                )
                if not curso.nombre:
                    continue
                GestorAcademico.cursos[curso.nombre] = curso
                for nombre_a in d.get("asignaturas", []):
                    asig_obj = GestorAcademico.buscarAsignatura(nombre_a)
                    if asig_obj:
                        curso.asignarCurso(asig_obj, silencioso=True)

        # 5. Periodos (resuelve cada asignatura del periodo a la instancia viva de Asignatura)
        for d in GestorAcademico._leer_json(GestorAcademico.RUTA_PERIODOS, []):
            asigs_periodo = []
            for a_raw in d.get("Asignaturas", []):
                nombre_a = a_raw.get("Nombre", "") if isinstance(a_raw, dict) else str(a_raw)
                asig_inst = GestorAcademico.buscarAsignatura(nombre_a)
                if not asig_inst and isinstance(a_raw, dict) and nombre_a:
                    asig_inst = Asignatura.desdeDiccionario(a_raw)
                    GestorAcademico.asignaturas[asig_inst.nombre] = asig_inst
                if asig_inst:
                    asigs_periodo.append(asig_inst)

            p = Periodo(
                d.get("Nombre", ""),
                d.get("Tiempo de inicio", ""),
                d.get("Tiempo de fin", ""),
                d.get("Parciales", 1),
                asignaturas=asigs_periodo,
            )
            if p.nombre:
                GestorAcademico.periodos[p.nombre] = p

    @staticmethod
    def asegurarCargado():
        if not GestorAcademico._cargado and not GestorAcademico._cargando:
            GestorAcademico.cargarInstancias()

    @staticmethod
    def buscarPeriodo(nombre):
        GestorAcademico.asegurarCargado()
        objetivo = str(nombre).strip().lower()
        for p in GestorAcademico.periodos.values():
            if p.nombre.lower() == objetivo:
                return p
        return None

    @staticmethod
    def buscarAsignatura(nombre):
        GestorAcademico.asegurarCargado()
        objetivo = str(nombre).strip().lower()
        for a in GestorAcademico.asignaturas.values():
            if a.nombre.lower() == objetivo:
                return a
        return None

    @staticmethod
    def buscarCurso(nombre):
        GestorAcademico.asegurarCargado()
        objetivo = str(nombre).strip().lower()
        for c in GestorAcademico.cursos.values():
            if c.nombre.lower() == objetivo:
                return c
        return None

    @staticmethod
    def buscarDocente(nombre):
        GestorAcademico.asegurarCargado()
        objetivo = str(nombre).strip().lower()
        for d in GestorAcademico.docentes.values():
            if d.nombre.lower() == objetivo:
                return d
        return None

    @staticmethod
    def buscarJornada(horaClase):
        GestorAcademico.asegurarCargado()
        objetivo = str(horaClase).strip()
        for j in GestorAcademico.jornadas:
            if j.horaClase == objetivo:
                return j
        return None

    @staticmethod
    def eliminarPeriodo(nombre):
        p = GestorAcademico.buscarPeriodo(nombre)
        if not p:
            print(f"El periodo '{nombre}' no existe en el sistema.")
            return False
        GestorAcademico.periodos.pop(p.nombre, None)
        GestorAcademico.guardarPeriodos()
        print(f"Periodo '{p.nombre}' eliminado correctamente.")
        return True

    @staticmethod
    def eliminarAsignatura(nombre):
        a = GestorAcademico.buscarAsignatura(nombre)
        if not a:
            print(f"La asignatura '{nombre}' no existe en el sistema.")
            return False
        GestorAcademico.asignaturas.pop(a.nombre, None)
        for p in GestorAcademico.periodos.values():
            p.quitarAsignatura(a.nombre)
        for d in GestorAcademico.docentes.values():
            d.quitarAsignatura(a.nombre)
        for c in GestorAcademico.cursos.values():
            c.quitarAsignatura(a.nombre)
        GestorAcademico.guardarTodo()
        print(f"Asignatura '{a.nombre}' eliminada correctamente.")
        return True

    @staticmethod
    def eliminarCurso(nombre):
        c = GestorAcademico.buscarCurso(nombre)
        if not c:
            print(f"El curso '{nombre}' no existe en el sistema.")
            return False
        GestorAcademico.cursos.pop(c.nombre, None)
        for a in GestorAcademico.asignaturas.values():
            a.cursos = [cur for cur in a.cursos if cur.nombre.lower() != c.nombre.lower()]
        GestorAcademico.guardarCursos()
        print(f"Curso '{c.nombre}' eliminado correctamente.")
        return True

    @staticmethod
    def eliminarDocente(nombre):
        d = GestorAcademico.buscarDocente(nombre)
        if not d:
            print(f"El docente '{nombre}' no existe en el sistema.")
            return False
        GestorAcademico.docentes.pop(d.nombre, None)
        for a in GestorAcademico.asignaturas.values():
            a.docentes = [doc for doc in a.docentes if doc.nombre.lower() != d.nombre.lower()]
        GestorAcademico.guardarDocentes()
        print(f"Docente '{d.nombre}' eliminado correctamente.")
        return True

    @staticmethod
    def eliminarJornada(horaClase):
        j = GestorAcademico.buscarJornada(horaClase)
        if not j:
            print(f"La jornada '{horaClase}' no existe en el sistema.")
            return False
        GestorAcademico.jornadas.remove(j)
        for a in GestorAcademico.asignaturas.values():
            a.jornadas = [jor for jor in a.jornadas if jor.horaClase != j.horaClase]
        GestorAcademico.guardarJornadas()
        GestorAcademico.guardarAsignaturas()
        print(f"Jornada '{j.horaClase}' eliminada correctamente.")
        return True

    @staticmethod
    def guardarPeriodos():
        datos = [p.aDiccionario() for p in GestorAcademico.periodos.values()]
        GestorAcademico._escribir_json(GestorAcademico.RUTA_PERIODOS, datos)

    @staticmethod
    def guardarAsignaturas():
        datos = [a.aDiccionario() for a in GestorAcademico.asignaturas.values()]
        GestorAcademico._escribir_json(GestorAcademico.RUTA_ASIGNATURAS, datos)

    @staticmethod
    def guardarCursos():
        datos = [c.aDiccionario() for c in GestorAcademico.cursos.values()]
        GestorAcademico._escribir_json(GestorAcademico.RUTA_CURSOS, datos)

    @staticmethod
    def cargarCarreras():
        datos = GestorAcademico._leer_json(
            GestorAcademico.RUTA_CARRERAS, {}
        )

        GestorAcademico.carreras.clear()

        if isinstance(datos, dict):
            GestorAcademico.carreras.update(datos)

        return GestorAcademico.carreras

    @staticmethod
    def guardarCarreras():
        GestorAcademico._escribir_json(
            GestorAcademico.RUTA_CARRERAS,
            GestorAcademico.carreras
        )
    
    @staticmethod
    def guardarDocentes():
        datos = [d.aDiccionario() for d in GestorAcademico.docentes.values()]
        GestorAcademico._escribir_json(GestorAcademico.RUTA_DOCENTES, datos)

    @staticmethod
    def guardarJornadas():
        datos = [j.aDiccionario() for j in GestorAcademico.jornadas]
        GestorAcademico._escribir_json(GestorAcademico.RUTA_JORNADAS, datos)

    @staticmethod
    def guardarTodo():
        GestorAcademico.guardarJornadas()
        GestorAcademico.guardarAsignaturas()
        GestorAcademico.guardarDocentes()
        GestorAcademico.guardarCursos()
        GestorAcademico.guardarPeriodos()
        GestorAcademico.guardarCarreras()

class GestorHorario:
    DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]
    RUTA_DATOS = RUTA_DATOS
    RUTA_ARCHIVO = os.path.join(RUTA_DATOS, "horarios.json")

    def __init__(self, usuario):
        self.usuario = usuario
        self.horarios = {d: [] for d in GestorHorario.DIAS}
        self.horariosEliminados = []
        self.contadorID = 1
        self.cargarHorarios()

    def cargarHorarios(self):
        try:
            with open(self.RUTA_ARCHIVO, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)

            usuario_datos = datos.get(self.usuario, {})
            cargados = usuario_datos.get("horarios", {})
            self.horarios = {d: list(cargados.get(d, [])) for d in GestorHorario.DIAS}
            self.horariosEliminados = list(usuario_datos.get("eliminados", []))

            max_id = 0
            for dia in GestorHorario.DIAS:
                for h in self.horarios.get(dia, []):
                    if str(h.get("id", "")).isdigit():
                        max_id = max(max_id, int(h["id"]))
            for h in self.horariosEliminados:
                if str(h.get("id", "")).isdigit():
                    max_id = max(max_id, int(h["id"]))

            self.contadorID = max_id + 1
        except (FileNotFoundError, json.JSONDecodeError):
            self.horarios = {d: [] for d in GestorHorario.DIAS}
            self.horariosEliminados = []

    def guardarHorarios(self):
        os.makedirs(self.RUTA_DATOS, exist_ok=True)
        try:
            with open(self.RUTA_ARCHIVO, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except (FileNotFoundError, json.JSONDecodeError):
            datos = {}

        datos[self.usuario] = {
            "horarios": self.horarios,
            "eliminados": self.horariosEliminados,
        }

        with open(self.RUTA_ARCHIVO, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=4, ensure_ascii=False)

    def obtenerInstanciasHorario(self, periodo_nombre=None):
        from Clases.Horarios import Horario

        GestorAcademico.asegurarCargado()
        GestorAula.obtenerTodas()
        resultado = {d: [] for d in GestorHorario.DIAS}
        for dia in GestorHorario.DIAS:
            for item in self.horarios.get(dia, []):
                if periodo_nombre and str(item.get("periodo", "")).lower() != str(periodo_nombre).lower():
                    continue
                resultado[dia].append(Horario.desdeDiccionario(item, self.usuario, dia))
        return resultado

    def reemplazarHorariosPeriodo(self, nombre_periodo, lista_instancias_horario):
        for dia in GestorHorario.DIAS:
            self.horarios[dia] = [
                h for h in self.horarios.get(dia, [])
                if h.get("periodo", "") != nombre_periodo
            ]
        for h_obj in lista_instancias_horario:
            self.horarios[h_obj.dia].append(h_obj.aDiccionario())
        self.guardarHorarios()

    @staticmethod
    def convertirHora(hora):
        partes = str(hora).split(":")
        if len(partes) != 2:
            return -1
        try:
            h = int(partes[0])
            m = int(partes[1])
        except ValueError:
            return -1
        if h < 0 or h > 23 or m < 0 or m > 59:
            return -1
        return h * 60 + m

    def _verificarCruce(self, horarioEvaluar, dia, idExcluir=None):
        inicio1 = GestorHorario.convertirHora(horarioEvaluar["horaInicio"])
        fin1 = GestorHorario.convertirHora(horarioEvaluar["horaFin"])
        lista_dia = self.horarios.get(dia, [])
        periodo_eval = horarioEvaluar.get("periodo", "")

        for otro in lista_dia:
            if idExcluir is not None and str(otro["id"]) == str(idExcluir):
                continue
            if periodo_eval and otro.get("periodo") and otro.get("periodo") != periodo_eval:
                continue

            inicio2 = GestorHorario.convertirHora(otro["horaInicio"])
            fin2 = GestorHorario.convertirHora(otro["horaFin"])
            hayCruce = inicio1 < fin2 and inicio2 < fin1

            if hayCruce:
                if horarioEvaluar.get("docente") and horarioEvaluar["docente"] == otro.get("docente"):
                    print(f"Conflicto el día {dia}: El docente '{horarioEvaluar['docente']}' ya tiene clase a esa hora.")
                    return True
                if horarioEvaluar.get("aula") and horarioEvaluar["aula"] == otro.get("aula"):
                    print(f"Conflicto el día {dia}: El aula '{horarioEvaluar['aula']}' está ocupada a esa hora.")
                    return True
                if (
                    horarioEvaluar.get("carrera") == otro.get("carrera")
                    and str(horarioEvaluar.get("semestre", horarioEvaluar.get("nivel", "")))
                    == str(otro.get("semestre", otro.get("nivel", "")))
                    and horarioEvaluar.get("paralelo") == otro.get("paralelo")
                ):
                    print(
                        f"Conflicto el día {dia}: El grupo (Carrera, Nivel, Paralelo) "
                        "ya tiene otra clase asignada a esa hora."
                    )
                    return True
        return False

class GestorEstructuraAcademica:
    RUTA_DATOS = RUTA_DATOS
    RUTA_ARCHIVO = os.path.join(RUTA_DATOS, "estructuraAcademica.json")

    @staticmethod
    def cargarDatos():
        try:
            with open(GestorEstructuraAcademica.RUTA_ARCHIVO, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
            return datos if isinstance(datos, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    @staticmethod
    def guardarDatos(datos):
        os.makedirs(GestorEstructuraAcademica.RUTA_DATOS, exist_ok=True)
        with open(GestorEstructuraAcademica.RUTA_ARCHIVO, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=4, ensure_ascii=False)
        return True

class GestorLog:
    RUTA_ARCHIVO = os.path.join(RUTA_DATOS, "logs.json")

    @staticmethod
    def cargar():
        try:
            with open(GestorLog.RUTA_ARCHIVO, "r", encoding="utf-8") as f:
                logs = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
        return logs if isinstance(logs, list) else []

    @staticmethod
    def registrar(usuario, rol, accion, detalle=""):
        os.makedirs(RUTA_DATOS, exist_ok=True)
        logs = GestorLog.cargar()
        logs.append({
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": usuario,
            "rol": rol,
            "accion": accion,
            "detalle": detalle,
        })
        with open(GestorLog.RUTA_ARCHIVO, "w", encoding="utf-8") as f:
            json.dump(logs, f, indent=4, ensure_ascii=False)