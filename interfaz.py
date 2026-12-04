# interfaz.py - Módulo de Interfaz Gráfica (Tkinter)
# Proyecto Programado 3 - Taller de Programación
# RT-03: etiquetas con preguntas, botones Sí/No, formularios, controles de partida
# RF-01, RF-13: pantalla inicial, estado actual, mensajes de resultado y error

import tkinter as tk

import persistencia
from arbol import NodoPregunta

TITULO_APLICACION = "Adivina en qué estoy pensando"


def mostrar_pantalla_inicial(ventana_principal, al_iniciar, al_cargar, al_salir):
    #E: ventana_principal (Tkinter), al_iniciar (callback), al_cargar (callback), al_salir (callback)
    #S: None (dibuja la pantalla inicial en ventana_principal, RF-01)
    #R: ventana_principal es una ventana Tkinter válida
    for w in ventana_principal.winfo_children():
        w.destroy()
    marco_principal = tk.Frame(ventana_principal)
    marco_principal.pack(pady=25)
    tk.Label(marco_principal, text=TITULO_APLICACION, font=("Arial", 18, "bold")).pack()
    tk.Label(marco_principal,
             text="El sistema intentará adivinar un elemento con preguntas de Sí o No.\n"
                  "Puede cargar un árbol guardado o iniciar con el árbol por defecto.",
             font=("Arial", 10)).pack(pady=8)
    marco_botones = tk.Frame(ventana_principal)
    marco_botones.pack(pady=15)
    tk.Button(marco_botones, text="Iniciar partida", font=("Arial", 11, "bold"), width=20,
              command=al_iniciar).pack(side=tk.LEFT, padx=8)
    tk.Button(marco_botones, text="Cargar árbol desde archivo", font=("Arial", 11), width=22,
              command=al_cargar).pack(side=tk.LEFT, padx=8)
    tk.Button(marco_botones, text="Salir", font=("Arial", 11), width=14,
              command=al_salir).pack(side=tk.LEFT, padx=8)


class VentanaJuego:
    #E: ventana_principal (Tkinter), arbol (Arbol), al_nueva_partida (callback), al_volver (callback)
    #S: None (crea la ventana de partida y llama a iniciar_partida())
    #R: ventana_principal es ventana principal válida, arbol es Arbol válido
    def __init__(self, ventana_principal, arbol, al_nueva_partida=None, al_volver=None):
        self.ventana_principal = ventana_principal
        self.arbol = arbol
        self.nodo_actual = arbol.raiz
        self.al_nueva_partida = al_nueva_partida
        self.al_volver = al_volver
        self.ventana = tk.Toplevel(ventana_principal)
        self.ventana.title("Partida - " + TITULO_APLICACION)
        self.ventana.protocol("WM_DELETE_WINDOW", self._volver_menu)
        self._crear_widgets()
        self.iniciar_partida()
        self.ventana.grab_set()  # no permite varias ventanas de partida a la vez

    def _crear_widgets(self):
        #E: ninguno
        #S: None (crea todos los widgets de la ventana)
        #R: ninguno
        tk.Label(self.ventana, text=TITULO_APLICACION, font=("Arial", 13, "bold")).pack(pady=8)
        self.etiqueta_pregunta = tk.Label(self.ventana, text="", font=("Arial", 12), fg="blue",
                                     wraplength=430, justify="center")
        self.etiqueta_pregunta.pack(pady=10)
        self.etiqueta_mensaje = tk.Label(self.ventana, text="", fg="gray", font=("Arial", 10),
                                    wraplength=430, justify="center")
        self.etiqueta_mensaje.pack()
        # Botones de respuesta Sí / No
        self.marco_respuestas = tk.Frame(self.ventana)
        self.marco_respuestas.pack(pady=10)
        self.boton_si = tk.Button(self.marco_respuestas, text="Sí", font=("Arial", 12), width=12,
                                height=2, command=self.respuesta_si)
        self.boton_si.pack(side=tk.LEFT, padx=15)
        self.boton_no = tk.Button(self.marco_respuestas, text="No", font=("Arial", 12), width=12,
                                height=2, command=self.respuesta_no)
        self.boton_no.pack(side=tk.RIGHT, padx=15)
        # Formulario de aprendizaje (RF-08, RF-09, RF-10, RF-14)
        self.marco_aprendizaje = tk.Frame(self.ventana)
        tk.Label(self.marco_aprendizaje, text="Respuesta correcta:").pack(side=tk.LEFT, padx=2)
        self.entrada_respuesta = tk.Entry(self.marco_aprendizaje, font=("Arial", 10), width=18)
        self.entrada_respuesta.pack(side=tk.LEFT, padx=2)
        tk.Label(self.marco_aprendizaje, text="Pregunta diferenciadora:").pack(side=tk.LEFT, padx=2)
        self.entrada_pregunta_diferenciadora = tk.Entry(self.marco_aprendizaje, font=("Arial", 10), width=20)
        self.entrada_pregunta_diferenciadora.pack(side=tk.LEFT, padx=2)
        self.var_nuevo_si = tk.StringVar(value="")
        tk.Radiobutton(self.marco_aprendizaje, text="Sí", variable=self.var_nuevo_si,
                       value="Sí").pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(self.marco_aprendizaje, text="No", variable=self.var_nuevo_si,
                       value="No").pack(side=tk.LEFT, padx=2)
        self.boton_aprender = tk.Button(self.marco_aprendizaje, text="Aprender y guardar",
                                      font=("Arial", 10), command=self._guardar_aprendizaje)
        self.boton_aprender.pack(side=tk.LEFT, padx=4)
        # Botones de fin de partida (RF-07, RF-12)
        self.marco_fin = tk.Frame(self.ventana)
        self.boton_nueva_partida = tk.Button(self.marco_fin, text="Nueva partida",
                                            font=("Arial", 11), command=self._nueva_partida)
        self.boton_volver = tk.Button(self.marco_fin, text="Volver al menú",
                                    font=("Arial", 11), command=self._volver_menu)
        self.boton_salir = tk.Button(self.marco_fin, text="Salir",
                                   font=("Arial", 11), command=self.ventana_principal.destroy)
        # Botón de guardado manual (RF-10)
        self.boton_guardar = tk.Button(self.ventana, text="Guardar árbol",
                                     font=("Arial", 10), command=self._guardar)
        self.boton_guardar.pack(pady=5)  # muestra el botón de guardado manual

    # ------------------------------------------------------------------
    # Flujo de la partida (RF-04, RF-05, RF-06)
    # ------------------------------------------------------------------
    def iniciar_partida(self):
        #E: ninguno
        #S: None (reinicia la partida al nodo raíz y muestra el estado actual)
        #R: ventana abierta
        self.nodo_actual = self.arbol.raiz
        self.etiqueta_mensaje.config(text="")
        self._esconder_formulario_aprendizaje()
        self._esconder_botones_fin()
        self.continuar()

    def continuar(self):
        #E: ninguno
        #S: None (muestra la pregunta o intenta adivinar si se llegó a una hoja)
        #R: ninguno
        if isinstance(self.nodo_actual, NodoPregunta):
            self._mostrar_pregunta()
        else:
            self._intentar_adivinar()

    def _mostrar_pregunta(self):
        #E: ninguno
        #S: None (muestra el texto de la pregunta y habilita los botones Sí/No)
        #R: nodo_actual es NodoPregunta
        self.etiqueta_pregunta.config(text=self.nodo_actual.pregunta)
        self.boton_si.config(command=self.respuesta_si)
        self.boton_no.config(command=self.respuesta_no)
        self._mostrar_botones()

    def respuesta_si(self):
        #E: ninguno
        #S: None (mueve a hijo Sí y continúa)
        #R: ninguno
        self.nodo_actual = self.arbol.mover(self.nodo_actual, True)
        self.continuar()

    def respuesta_no(self):
        #E: ninguno
        #S: None (mueve a hijo No y continúa)
        #R: ninguno
        self.nodo_actual = self.arbol.mover(self.nodo_actual, False)
        self.continuar()

    def _intentar_adivinar(self):
        #E: ninguno
        #S: None (muestra: "¿Estabas pensando en X?" con los botones Sí/No)
        #R: nodo_actual es NodoRespuesta
        hoja = self.nodo_actual
        self.etiqueta_pregunta.config(text="¿Estabas pensando en %s?" % hoja.respuesta)
        self.etiqueta_mensaje.config(text="")
        self._esconder_formulario_aprendizaje()
        self._esconder_botones_fin()
        self.boton_si.config(command=self._adivinado_correcto)
        self.boton_no.config(command=self._adivinado_incorrecto)
        self._mostrar_botones()

    # ------------------------------------------------------------------
    # Resultados de la partida (RF-07)
    # ------------------------------------------------------------------
    def _adivinado_correcto(self):
        #E: ninguno
        #S: None (muestra mensaje de éxito y los botones de fin de partida)
        #R: ninguno
        self.etiqueta_mensaje.config(text="¡Gané! Adiviné: %s." % self.nodo_actual.respuesta,
                                fg="green")
        self._esconder_botones()
        self._mostrar_botones_fin()

    def _adivinado_incorrecto(self):
        #E: ninguno
        #S: None (muestra el formulario de aprendizaje, RF-08)
        #R: ninguno
        self.etiqueta_mensaje.config(text="Respuesta incorrecta. El sistema aprenderá una nueva "
                                     "pregunta que diferencie la nueva respuesta.",
                                fg="red")
        self._esconder_botones()
        self._mostrar_formulario_aprendizaje()

    # ------------------------------------------------------------------
    # Aprendizaje (RF-09, RF-10, RF-14)
    # ------------------------------------------------------------------
    def _mostrar_formulario_aprendizaje(self):
        #E: ninguno
        #S: None (borra y muestra el formulario de aprendizaje)
        #R: ninguno
        self.entrada_respuesta.delete(0, tk.END)
        self.entrada_pregunta_diferenciadora.delete(0, tk.END)
        self.var_nuevo_si.set("")
        self.marco_aprendizaje.pack(pady=10)

    def _guardar_aprendizaje(self):
        #E: ninguno
        #S: None (valida, aprende, guarda y muestra mensaje; o muestra error si faltan datos)
        #R: ninguno
        respuesta_ok = self.entrada_respuesta.get().strip()
        preg_ok = self.entrada_pregunta_diferenciadora.get().strip()
        si_ok = self.var_nuevo_si.get()
        if not respuesta_ok or not preg_ok or si_ok not in ("Sí", "No"):
            self.etiqueta_mensaje.config(
                text="Complete todos los campos: respuesta correcta, pregunta "
                     "diferenciadora y Sí o No para la nueva respuesta.",
                fg="red")
            return
        hoja = self.nodo_actual
        ok = self.arbol.aprender(hoja, respuesta_ok, preg_ok, si_ok == "Sí")
        if not ok:
            self.etiqueta_mensaje.config(text="Error: no se está en una hoja de respuesta.",
                                    fg="red")
            return
        # El árbol ya se modificó; ocultamos el formulario para no insertar dos veces
        self._esconder_formulario_aprendizaje()
        guardado = persistencia.guardar_arbol(self.arbol, persistencia.ARCHIVO_PREDETERMINADO)
        if not guardado:
            self.etiqueta_mensaje.config(text="Aprendido, pero no se pudo guardar el archivo.",
                                    fg="red")
            self._mostrar_botones_fin()
            return
        self.etiqueta_mensaje.config(text="¡Aprendido! Nueva pregunta en el árbol: %s" % preg_ok,
                                fg="blue")
        self._mostrar_botones_fin()

    def _guardar(self):
        #E: ninguno
        #S: None (guarda manualmente y muestra resultado)
        #R: ninguno
        ok = persistencia.guardar_arbol(self.arbol, persistencia.ARCHIVO_PREDETERMINADO)
        if ok:
            self.etiqueta_mensaje.config(text="Árbol guardado en " + persistencia.ARCHIVO_PREDETERMINADO,
                                    fg="blue")
        else:
            self.etiqueta_mensaje.config(text="No se pudo guardar el archivo.", fg="red")

    # ------------------------------------------------------------------
    # Controles de fin de partida (RF-07, RF-12)
    # ------------------------------------------------------------------
    def _mostrar_botones_fin(self):
        #E: ninguno
        #S: None (muestra Nueva partida, Volver al menú y Salir)
        #R: ninguno
        self.marco_fin.pack(pady=12)
        self.boton_nueva_partida.pack(side=tk.LEFT, padx=5)
        self.boton_volver.pack(side=tk.LEFT, padx=5)
        self.boton_salir.pack(side=tk.LEFT, padx=5)

    def _nueva_partida(self):
        #E: ninguno
        #S: None (destruye la ventana y pide iniciar otra partida desde la raíz)
        #R: ninguno
        self.ventana.destroy()
        if self.al_nueva_partida is not None:
            self.al_nueva_partida()

    def _volver_menu(self):
        #E: ninguno
        #S: None (destruye la ventana y vuelve a la pantalla inicial)
        #R: ninguno
        self.ventana.destroy()
        if self.al_volver is not None:
            self.al_volver()

    # ------------------------------------------------------------------
    # Métodos auxiliares de visibilidad (RF-13)
    # ------------------------------------------------------------------
    def _mostrar_botones(self):
        #E: ninguno
        #S: None (muestra los botones Sí y No)
        #R: ninguno
        self.boton_si.pack(side=tk.LEFT, padx=15)
        self.boton_no.pack(side=tk.RIGHT, padx=15)

    def _esconder_botones(self):
        #E: ninguno
        #S: None (oculta los botones Sí y No)
        #R: ninguno
        self.boton_si.forget()
        self.boton_no.forget()

    def _esconder_formulario_aprendizaje(self):
        #E: ninguno
        #S: None (oculta el formulario de aprendizaje)
        #R: ninguno
        self.marco_aprendizaje.forget()

    def _esconder_botones_fin(self):
        #E: ninguno
        #S: None (oculta los botones de fin de partida)
        #R: ninguno
        self.marco_fin.forget()


def abrir_partida(ventana_principal, arbol, al_nueva_partida=None, al_volver=None):
    #E: ventana_principal (Tkinter), arbol (Arbol), al_nueva_partida (callback), al_volver (callback)
    #S: VentanaJuego - ventana abierta con la partida iniciada
    #R: ventana_principal es ventana principal válida, arbol es Arbol válido
    return VentanaJuego(ventana_principal, arbol, al_nueva_partida=al_nueva_partida,
                        al_volver=al_volver)
