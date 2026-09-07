# Animaciones de las soluciones - TAP 2026

Una animacion estilo 3blue1brown (Manim) por cada problema resuelto en el
contest, junto con la traduccion a Python de la solucion original en C++.

Problemas resueltos (los que tienen carpeta en el repo):
**A, B, C, F, I, J, K, L, M, N**.

| Problema | Nombre | Solucion Python | Animacion | Estado |
|---|---|---|---|---|
| A | A la mitad | `A/solucion.py` | `A/animacion.py` (`ProblemaA`) | listo |
| B | Bitacora rosarina | - | - | pendiente |
| C | - | - | - | pendiente |
| F | - | - | - | pendiente |
| I | - | - | - | pendiente |
| J | - | - | - | pendiente |
| K | - | - | - | pendiente |
| L | - | - | - | pendiente |
| M | - | - | - | pendiente |
| N | - | - | - | pendiente |

## Como correr

Todo se maneja con `uv` desde esta carpeta (`animaciones/`).

Instalar dependencias (crea `.venv` con Python 3.12):

```bash
uv sync
```

Correr la traduccion Python contra un caso de ejemplo:

```bash
uv run python A/solucion.py < ../A/A1.in
```

Renderizar la animacion (borrador rapido, 480p15):

```bash
uv run manim render -ql --disable_caching A/animacion.py ProblemaA
```

Renderizar la version final (1080p60):

```bash
uv run manim render -qh --disable_caching A/animacion.py ProblemaA
```

El video queda en `media/videos/animacion/1080p60/ProblemaA.mp4`
(`media/` esta en `.gitignore`: los videos se regeneran, no se versionan).

## Requisitos del sistema

* Python 3.12 (lo instala `uv` solo; esta fijado en `.python-version`).
  Con Python 3.14 falla: `glcontext` no publica wheels y quiere Visual Studio.
* `ffmpeg` en el PATH (para armar el mp4).
* LaTeX solo hace falta si una escena usa `MathTex`/`Tex`; las escenas actuales
  usan `Text`, asi que no es obligatorio.

## El lenguaje visual (que hace que todas se parezcan)

`comun/estilo.py` concentra el estilo para que las 10 animaciones se sientan
una sola serie:

* **Paleta**: fondo `#0E1116`, texto `#E8EAED`, azul `#3FA9F5` como acento,
  amarillo `#FFC857` para "mira aca", verde/rojo para si/no.
* **`portada(letra, nombre, idea)`**: placa de titulo con la letra del problema
  y la idea central en una frase.
* **`PaginaEnunciado`**: el enunciado completo en pantalla, con corte de linea
  automatico y una pista al pie ("podes pausar para leerlo con calma"). El
  tiempo en pantalla sale de `tiempo_de_lectura()`, a ritmo de lectura rapida:
  la pagina esta para el que quiera leerla, y para eso puede pausar.
* **`TablaEjemplos`**: los casos de ejemplo del enunciado, entrada -> salida.
* **`PanelCodigo`**: el codigo Python en una ventana, con un resaltador
  amarillo semitransparente que se desliza a la linea que se esta ejecutando
  (`panel.ir_a(escena, n)`).
* **`PanelVariables`**: tabla `nombre = valor` que se actualiza con
  `vars.asignar(escena, "t", 3723)`.
* **`Terminal`**: cajita con `entrada` y `salida`, para mostrar el caso de
  ejemplo tal cual entra y sale.

Cada problema aporta ademas su propia **metafora visual** en su archivo: en A
es una linea de tiempo de 0 a 5 horas.

## La estructura narrativa (la misma para todos)

1. **Portada**: letra, nombre, y la idea del problema en una frase.
2. **El enunciado completo**, tal cual sale del cuaderno de problemas, en dos
   paginas: el relato, y despues entrada / salida / ejemplos. Es para quien
   quiera leerlo antes de que empecemos a explicarlo.
3. **La idea**: el enunciado en dos renglones y la observacion clave, contada
   con dibujos antes de mostrar una sola linea de codigo.
4. **El tablero**: aparece el codigo a la izquierda; a la derecha la metafora
   visual, las variables y la terminal.
5. **Los casos**: se ejecuta cada `.in` de la carpeta del problema, siguiendo
   el codigo linea por linea, con las variables actualizandose y la salida
   comparada contra la esperada (tilde verde).
6. **Cierre**: la moraleja en una frase.

Las salidas esperadas estan `assert`-eadas dentro de la escena, asi que si la
traduccion a Python se rompe, el render falla en vez de mentir.

## Bitacora (decisiones y tropiezos)

* **Rama**: `animaciones`. No toca nada del codigo del contest; todo vive en
  `animaciones/`.
* **Python 3.12, no 3.14**: `uv add manim` con 3.14 intento compilar
  `glcontext` desde el sdist y murio con "Unable to find a compatible Visual
  Studio installation". Fijar 3.12 (`uv python pin 3.12`) resuelve: hay wheels.
* **Estilo compartido antes que la primera animacion**: `comun/estilo.py` se
  escribio pensando en las 10, no solo en A. Si algo del estilo no gusta, se
  cambia una vez y se re-renderiza todo.
* **Bugs de layout encontrados mirando frames** (render `-ql`, `ffmpeg -ss` y
  mirar el PNG - mucho mas rapido que mirar el video entero):
  * la `Terminal` posicionaba sus rotulos contra el marco pero no los metia en
    el `VGroup`, asi que al mover la terminal los textos se quedaban encima del
    codigo. Ahora todo entra al grupo en `__init__`.
  * el resaltador de linea usaba `set_opacity(1)`, que tapaba el texto con un
    bloque amarillo solido. Ahora anima `set_fill(opacity=0.20)`.
  * la salida del caso anterior quedaba en la terminal al empezar el siguiente;
    se agrego `terminal.limpiar()` al inicio de cada caso.
  * el tilde de "caso correcto" se dibuja con dos `Line` en vez de usar el
    glifo `✓`, para no depender de que la fuente lo tenga.
* **El enunciado completo va antes de la explicacion** (pedido explicito): dos
  paginas de texto plano. Para no convertir el video en una diapositiva de 45
  segundos, el tiempo en pantalla va a ritmo de lectura rapida (~360 palabras
  por minuto) y se avisa al pie que se puede pausar.
* **Ojo con los ejemplos**: el cuaderno trae como ejemplo 2 la entrada `3 1 2`,
  pero `A/A2.in` del repo tiene `3 2 1` (las dos dan `+`). La pagina del
  enunciado muestra los ejemplos oficiales; la traza ejecuta los `.in` del
  repo, y por eso cada caso se rotula con el nombre del archivo.
* **`--disable_caching`**: mientras se itera, el cache de Manim confunde mas de
  lo que ahorra.
