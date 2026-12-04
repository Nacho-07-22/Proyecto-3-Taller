# main.py - Punto de entrada principal del proyecto (RT-01)
# Proyecto Programado 3 - Taller de Programación
# Ejecutar: python main.py

import tkinter as tk
from tkinter import filedialog, messagebox

import interfaz
import persistencia

ventana_principal = None
arbol_actual = None


def _iniciar_partida():
    #E: ninguno
    #S: None (abre una ventana de partida con el árbol actual, el guardado o el predeterminado)
    #R: ventana_principal existe como ventana principal
    interfaz.abrir_partida(ventana_principal, _arbol_para_nueva_partida(),
                          al_nueva_partida=_iniciar_partida, al_volver=_mostrar_menu)


def _arbol_para_nueva_partida():
    #E: ninguno
    #S: Arbol - árbol para una nueva partida: el cargado por el usuario (RF-02),
    #   el guardado automáticamente después de aprender (RF-11) o el predeterminado (RF-03)
    #R: ninguno
    global arbol_actual
    if arbol_actual is not None:
        return arbol_actual
    arbol = persistencia.cargar_arbol(persistencia.ARCHIVO_PREDETERMINADO)
    if arbol is not None:
        arbol_actual = arbol
        return arbol
    arbol_actual = persistencia.cargar_predeterminado()
    return arbol_actual


def _cargar_arbol_desde_archivo():
    #E: ninguno
    #S: None (carga un árbol desde archivo o muestra mensaje claro si falla, RF-02)
    #R: ninguno
    ruta = filedialog.askopenfilename(
        title="Seleccione un archivo de árbol de decisión",
        filetypes=[("JSON", "*.json"), ("Todos los archivos", "*.*")])
    if not ruta:
        return
    arbol = persistencia.cargar_arbol(ruta)
    if arbol is None:
        messagebox.showerror("Error al cargar",
                             "No se pudo leer el archivo o su formato no es válido.")
        return
    global arbol_actual
    arbol_actual = arbol
    messagebox.showinfo("Árbol cargado", "El árbol se cargó correctamente desde: %s" % ruta)


def _salir():
    #E: ninguno
    #S: None (destruye la ventana principal y cierra la aplicación)
    #R: ventana_principal existe como ventana principal
    ventana_principal.destroy()


def _mostrar_menu():
    #E: ninguno
    #S: None (dibuja la pantalla inicial, RF-01)
    #R: ventana_principal existe como ventana principal
    interfaz.mostrar_pantalla_inicial(ventana_principal, al_iniciar=_iniciar_partida,
                                      al_cargar=_cargar_arbol_desde_archivo,
                                      al_salir=_salir)


def main():
    #E: ninguno
    #S: None (inicializa la aplicación y corre el loop de Tkinter)
    #R: ninguno
    global ventana_principal
    ventana_principal = tk.Tk()
    ventana_principal.title(interfaz.TITULO_APLICACION)
    ventana_principal.geometry("620x340")
    ventana_principal.resizable(False, False)
    _mostrar_menu()
    ventana_principal.mainloop()


if __name__ == "__main__":
    main()
