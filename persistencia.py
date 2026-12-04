# persistencia.py - Manejo de archivos para el árbol de decisión (RT-05, RF-02)
# Proyecto Programado 3 - Taller de Programación
# El formato es JSON y permite reconstruir el árbol completo

import json
import os

from arbol import Arbol, arbol_predeterminado

CARPETA_BASE = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_PREDETERMINADO = os.path.join(CARPETA_BASE, "arbol_guardado.json")


def cargar_arbol(ruta):
    #E: ruta (str) - archivo a leer
    #S: Arbol o None si no existe, está vacío, no es JSON o no reconstruye el árbol
    #R: RF-02: archivo que exista o None
    if ruta is None:
        return None  # sin ruta -> no hay nada que cargar
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            texto = f.read()
    except (OSError, ValueError, TypeError):
        return None  # archivo no existe, no se puede leer o no es JSON válido
    if not texto.strip():
        return None
    try:
        datos = json.loads(texto)
    except ValueError:
        return None
    return Arbol.desde_diccionario(datos)


def guardar_arbol(arbol, ruta):
    #E: arbol (Arbol), ruta (str) - archivo de salida
    #S: bool - True si se guardó, False si hubo error de escritura
    #R: ninguno
    if arbol is None or ruta is None:
        return False  # nada que guardar o sin ruta -> no fallar
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(arbol.a_diccionario(), f, ensure_ascii=False, indent=2)
        return True
    except (OSError, ValueError, TypeError):
        return False


def cargar_predeterminado():
    #E: ninguno
    #S: Arbol con el árbol inicial por defecto
    #R: RF-03: ninguno
    return arbol_predeterminado()
