# Documento de diseño orientado a objetos — Árbol de Decisión Interactivo

Proyecto Programado 3 — Taller de Programación — 24 de noviembre de 2026

## 1. Clases creadas

- `Nodo` (`arbol.py`): nodo base de todo el árbol.
  - Atributos: `padre` (Nodo o None).
  - Métodos: `es_pregunta()`, `es_hoja()`.
- `NodoPregunta` (`arbol.py`): nodo interior que divide el camino en Sí/No.
  - Atributos: `pregunta` (str), `si` (Nodo), `no` (Nodo).
- `NodoRespuesta` (`arbol.py`): nodo hoja que representa una respuesta final posible (RF-06).
  - Atributos: `respuesta` (str).
- `Arbol` (`arbol.py`): representa el árbol binario completo de decisión (RT-04).
  - Atributos: `raiz` (Nodo).
  - Métodos: `mover()`, `aprender()`, `_reemplazar()`, `a_diccionario()`, `desde_diccionario()`,
    `validar_estructura()`, `contar_hojas()`.
- `VentanaJuego` (`interfaz.py`): controlador de una partida en la interfaz (RF-01, RF-13).
  - Atributos: `arbol`, `nodo_actual`, `ventana`, `ventana_principal` y los widgets de la ventana.
  - Métodos: `iniciar_partida()`, `continuar()`, `respuesta_si()`, `respuesta_no()`,
    `_intentar_adivinar()`, `_adivinado_correcto()`, `_adivinado_incorrecto()`,
    `_guardar_aprendizaje()`, `_guardar()`, `_nueva_partida()`, `_volver_menu()`.
  - `__init__` abre un `tk.Toplevel` sobre `ventana_principal` y llama `grab_set()`.

## 2. Responsabilidad de cada clase

- `Nodo` / `NodoPregunta` / `NodoRespuesta`: definen la estructura del árbol: diferencian nodos
  de pregunta y nodos de respuesta, los enlazan (hijo `si`, hijo `no`) y registran el `padre`.
- `Arbol`: mantiene la raíz y realiza operaciones sobre el árbol completo:
  recorrido (`mover`), aprendizaje (`aprender`), reemplazo interno (`_reemplazar`),
  serialización (`a_diccionario` / `desde_diccionario`) y validación (`validar_estructura`).
- `VentanaJuego`: no toca la lógica del árbol directamente; envía las respuestas del usuario
  a `Arbol.mover()` y mueve `nodo_actual`; muestra mensajes de resultado y error;
  lanza el formulario de aprendizaje cuando se produce un fallo (`adivinó incorrecto`).
- `persistencia` (módulo funcional, `persistencia.py`): carga y guarda el árbol en archivo.

## 3. Atributos principales

- `Nodo`: `padre`.
- `NodoPregunta`: `pregunta`, `si`, `no`.
- `NodoRespuesta`: `respuesta`.
- `Arbol`: `raiz`.
- `VentanaJuego`: `arbol`, `nodo_actual` (posición actual de la partida), `ventana` (Toplevel),
  `ventana_principal` (ventana principal de Tkinter), `al_nueva_partida`, `al_volver`.

## 4. Métodos principales

- `Nodo.es_pregunta()` / `Nodo.es_hoja()`: identifican el tipo de nodo.
- `Arbol.mover(nodo, respuesta)`: avanza al hijo Sí o No según la respuesta del usuario; si
  llega a una hoja, la devuelve como posible adivinanza.
- `Arbol.aprender(hoja, respuesta_correcta, pregunta_diferenciadora, respuesta_nueva_si)`:
  reemplaza la hoja incorrecta por una pregunta diferenciadora que tiene dos ramas: la nueva
  respuesta correcta y la respuesta incorrecta anterior; devuelve `True` si se aplicó.
- `Arbol.a_diccionario()` / `Arbol.desde_diccionario(datos)`: serialización y deserialización;
  `desde_diccionario` devuelve `None` si el formato no permite reconstruir el árbol (RT-05).
- `Arbol.contar_hojas()`: número de respuestas (hojas).
- `VentanaJuego.iniciar_partida()`: reinicia la partida al nodo raíz (RF-12).
- `VentanaJuego.respuesta_si()` / `respuesta_no()`: envían la respuesta al árbol (RF-04).
- `VentanaJuego._guardar_aprendizaje()`: valida campos no vacíos (RF-14), aplica
  `Arbol.aprender()` y guarda automáticamente (RF-10).

## 5. Relación entre clases

```
Arbol
 ├─ raiz: NodoPregunta
 │    ├─ pregunta: str
 │    ├─ si: Nodo (siempre NodoPregunta o NodoRespuesta)
 │    ├─ no: Nodo
 │    └─ padre: None (raíz)
 └─ NodoPregunta.si / .no → Nodo
      └─ NodoRespuesta.respuesta: str, padre: NodoPregunta
```

`VentanaJuego` usa una instancia de `Arbol` como modelo; `main.py` armó el flujo entre
pantalla inicial, `VentanaJuego` y el módulo `persistencia`. `main._arbol_para_nueva_partida()`
elige el árbol: el cargado por el usuario, el guardado `arbol_guardado.json`, o el predeterminado.

## 6. Forma en que se representa el árbol

El árbol se representa con objetos anidados: un `NodoPregunta` contiene dos referencias,
`si` y `no`, que apuntan a los siguientes niveles; los nodos hoja son `NodoRespuesta` con
`respuesta` (el texto). En el archivo (JSON) la estructura equivalente es:

```json
{
  "version": 1,
  "raiz": {
    "tipo": "pregunta",
    "pregunta": "¿Es un animal?",
    "si": {"tipo": "respuesta", "respuesta": "perro"},
    "no": {"tipo": "respuesta", "respuesta": "computadora"}
  }
}
```

El archivo permite reconstruir todos los nodos, preguntas, respuestas y relaciones (RT-05).

## 7. Forma en que se recorre el árbol

La partida comienza en `Arbol.raiz` (`VentanaJuego.iniciar_partida`). Mientras
`nodo_actual` sea un `NodoPregunta`, se muestra la pregunta y el usuario responde Sí o No:

```
nodo_actual = arbol.raiz
while es NodoPregunta:
    mostrar(nodo_actual.pregunta)
    respuesta = Sí / No
    nodo_actual = arbol.mover(nodo_actual, respuesta)
```

Cuando se llega a un `NodoRespuesta`, el sistema pregunta si el usuario estaba pensando en
esa respuesta (intento de adivinanza).

## 8. Forma en que se agrega una nueva pregunta y respuesta

Cuando el usuario responde que no estaba pensando en la respuesta, se activa el aprendizaje:
el sistema pide la respuesta correcta, una pregunta diferenciadora y si para la nueva
respuesta el sí sería Sí o No. Luego `Arbol.aprender()` reemplaza la hoja anterior por una
`NodoPregunta` con dos hijos: el nuevo `NodoRespuesta` (correcto) y la hoja anterior.

## 9. Forma en que se guarda el árbol

`persistencia.guardar_arbol(arbol, ruta)` convierte el árbol con `Arbol.a_diccionario()` y lo escribe
en JSON con `indent=2`, `ensure_ascii=False`. El guardado automático ocurre justo después de
aprender (RF-10).

## 10. Forma en que se carga desde archivo

`persistencia.cargar_arbol(ruta)` lee el archivo, valida que exista, no esté vacío y que el
JSON contenga una estructura reconstruible con `Arbol.validar_estructura()`, y finalmente
construye el árbol con `Arbol.desde_diccionario()`. Si algo falla devuelve `None` y la interfaz
muestra un mensaje claro, permitiendo continuar con el árbol por defecto (RF-02).

## 11. Archivos de ejemplo

`Ejemplos/Ejemplo_01_Animales.json` … `Ejemplo_05_Lugares.json`: árboles guardados con el
motor de aprendizaje de la aplicación, cada uno con 12 respuestas posibles (más de 10).
