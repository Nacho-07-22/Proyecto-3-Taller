# arbol.py - Estructura de datos del Árbol de Decisión (Programación Orientada a Objetos)
# Proyecto Programado 3 - Taller de Programación
# Representa el árbol binario de decisión del juego "Adivina en qué estoy pensando"
# RF-03, RF-04, RF-05, RF-06, RT-04


class Nodo:
    #E: padre (Nodo o None)
    #S: None
    #R: clase base de todos los nodos del árbol
    def __init__(self, padre=None):
        self.padre = padre

    def es_pregunta(self):
        #E: ninguno
        #S: bool - True si el nodo es un NodoPregunta
        #R: ninguno
        return isinstance(self, NodoPregunta)

    def es_hoja(self):
        #E: ninguno
        #S: bool - True si el nodo es un NodoRespuesta (nodo final)
        #R: ninguno
        return isinstance(self, NodoRespuesta)


class NodoPregunta(Nodo):
    #E: pregunta (str), si (Nodo), no (Nodo), padre (Nodo o None)
    #S: None
    #R: nodo interior que divide el camino en Sí/No; RT-04: a lo más dos hijos
    def __init__(self, pregunta, si=None, no=None, padre=None):
        super().__init__(padre)
        self.pregunta = pregunta
        self.si = si
        self.no = no


class NodoRespuesta(Nodo):
    #E: respuesta (str), padre (Nodo o None)
    #S: None
    #R: hoja que representa una respuesta final posible (RF-06)
    def __init__(self, respuesta, padre=None):
        super().__init__(padre)
        self.respuesta = respuesta


class Arbol:
    #E: raiz (Nodo o None)
    #S: None
    #R: representa el árbol binario completo de decisión
    def __init__(self, raiz=None):
        self.raiz = raiz

    def mover(self, nodo, respuesta):
        #E: nodo (Nodo), respuesta (bool)
        #S: Nodo - el hijo según Sí/No; si el nodo es hoja, retorna la misma hoja
        #R: nodo no es None
        if isinstance(nodo, NodoPregunta):
            hijo = nodo.si if respuesta else nodo.no
            if hijo is not None:
                hijo.padre = nodo
            return hijo if hijo is not None else nodo
        return nodo

    def aprender(self, hoja, respuesta_correcta, pregunta_diferenciadora, respuesta_nueva_si):
        #E: hoja (Nodo), respuesta_correcta (str), pregunta_diferenciadora (str), respuesta_nueva_si (bool)
        #S: bool - True si el aprendizaje se aplicó; False si hoja no es una hoja de respuesta
        #R: RF-08/RF-09: reemplaza la hoja por una pregunta diferenciadora con dos hijos
        if hoja is None or not hoja.es_hoja():
            return False  # guarda: no hace nada si hoja es None o no es hoja
        nueva = NodoRespuesta(respuesta_correcta)
        preg = NodoPregunta(pregunta_diferenciadora)
        # Actualizamos la referencia del padre original (o la raíz)
        self._reemplazar(hoja, preg)
        # Rompemos el ciclo de referencias y armamos los dos hijos
        nueva.padre = preg
        hoja.padre = preg
        if respuesta_nueva_si:
            preg.si = nueva
            preg.no = hoja
        else:
            preg.si = hoja
            preg.no = nueva
        return True

    def _reemplazar(self, viejo, nuevo):
        #E: viejo (Nodo), nuevo (Nodo)
        #S: None (actualiza raíz o el hijo correspondiente del padre)
        #R: ninguno
        padre = viejo.padre
        if padre is None:
            self.raiz = nuevo
        else:
            if padre.si is viejo:
                padre.si = nuevo
            elif padre.no is viejo:
                padre.no = nuevo
        nuevo.padre = padre

    def a_diccionario(self):
        #E: ninguno
        #S: dict - representación serializable del árbol
        #R: ninguno
        def nodo_a_diccionario(n):
            if n is None:
                return None  # hijo faltante -> null en JSON
            if isinstance(n, NodoPregunta):
                return {
                    "tipo": "pregunta",
                    "pregunta": n.pregunta,
                    "si": nodo_a_diccionario(n.si) if n.si is not None else None,
                    "no": nodo_a_diccionario(n.no) if n.no is not None else None,
                }
            return {"tipo": "respuesta", "respuesta": n.respuesta}
        return {"version": 1, "raiz": nodo_a_diccionario(self.raiz)}

    @staticmethod
    def desde_diccionario(datos):
        #E: datos (dict parseado)
        #S: Arbol o None si el formato no permite reconstruir el árbol
        #R: RT-05/RF-02: estructura válida
        if not Arbol.validar_estructura(datos):
            return None

        def diccionario_a_nodo(d):
            if d["tipo"] == "respuesta":
                return NodoRespuesta(d["respuesta"])
            p = NodoPregunta(d["pregunta"], diccionario_a_nodo(d["si"]), diccionario_a_nodo(d["no"]))
            p.si.padre = p
            p.no.padre = p
            return p

        return Arbol(raiz=diccionario_a_nodo(datos["raiz"]))

    @staticmethod
    def validar_estructura(datos):
        #E: datos (objeto parseado)
        #S: bool - True si permite reconstruir un árbol válido
        #R: ninguno
        if not isinstance(datos, dict):
            return False
        return Arbol._validar_nodo(datos.get("raiz"))

    @staticmethod
    def _validar_nodo(n):
        #E: n (objeto)
        #S: bool - True si la estructura es válida
        #R: ninguno
        if not isinstance(n, dict):
            return False
        if n.get("tipo") == "respuesta":
            r = n.get("respuesta")
            return isinstance(r, str) and r.strip() != ""
        if n.get("tipo") == "pregunta":
            q = n.get("pregunta")
            if not isinstance(q, str) or q.strip() == "":
                return False
            return Arbol._validar_nodo(n.get("si")) and Arbol._validar_nodo(n.get("no"))
        return False

    def contar_hojas(self):
        #E: ninguno
        #S: int - número de respuestas (hojas) del árbol
        #R: ninguno
        def contar(n):
            if n is None:
                return 0
            if n.es_hoja():
                return 1
            return contar(n.si) + contar(n.no)
        return contar(self.raiz)


def arbol_predeterminado():
    #E: ninguno
    #S: Arbol con el árbol inicial por defecto (RF-03)
    #R: ninguno
    a = Arbol()
    a.raiz = NodoPregunta("¿Es un animal?")
    a.raiz.si = NodoRespuesta("perro")
    a.raiz.si.padre = a.raiz
    a.raiz.no = NodoRespuesta("computadora")
    a.raiz.no.padre = a.raiz
    return a
