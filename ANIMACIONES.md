# Animaciones de las soluciones - TAP 2026

Una animacion estilo 3blue1brown (Manim) por cada problema resuelto en el
contest, junto con la traduccion a Python de la solucion original en C++.

Problemas resueltos (los que tienen carpeta en el repo):
**A, B, C, F, I, J, K, L, M, N**.

Cada problema tiene todo junto en su propia carpeta:

```
A/A.cpp          la solucion del contest, tal cual se envio
A/A1.in ...      los casos de ejemplo
A/solucion.py    la misma solucion traducida a Python
A/animacion.py   la animacion que la explica (escena ProblemaA)
```

Lo compartido vive en la raiz: `comun/estilo.py` (el lenguaje visual),
`pyproject.toml` + `uv.lock` (un solo entorno para las diez) y
`renderizar_animaciones.py` (el script que las genera todas).

| Problema | Nombre |
|---|---|
| A | A la mitad |
| B | Bitacora rosarina |
| C | Confrontacion numerica |
| F | Flujo de mensajes |
| I | Incertidumbre en el torneo |
| J | Jugando TAPum |
| K | Kilogramos excedidos |
| L | Llenando el album |
| M | Mendocinos maniobrando malbec |
| N | Numero de palabras |

## Como generar los videos

Los videos **no se versionan**: se regeneran con el script de la raiz. Solo
hace falta tener `uv` en el PATH (arma el entorno solo) y `ffmpeg`.

```bash
python renderizar_animaciones.py
```

Eso verifica las diez traducciones contra el C++ y renderiza las diez
animaciones en 1080p60, que quedan en `media/videos/animacion/1080p60/`.

Otras formas de llamarlo:

```bash
python renderizar_animaciones.py -b
python renderizar_animaciones.py A B N
python renderizar_animaciones.py --verificar
```

(borrador rapido en 480p15; solo esos problemas; solo chequear las
traducciones sin renderizar.)

La verificacion **compila `<L>/<L>.cpp` de cero** y compara su salida con la de
`<L>/solucion.py` en cada `.in`, token a token. No usa los `.exe` que quedaron
del contest: estan desactualizados (`A.exe`, por ejemplo, todavia imprime una
linea de `DBG` que ya no esta en el fuente).

A mano, sin el script:

```bash
uv run python A/solucion.py < A/A1.in
```

```bash
uv run manim render -ql --disable_caching A/animacion.py ProblemaA
```

## Requisitos del sistema

* Python 3.12 (lo instala `uv` solo; esta fijado en `.python-version`).
  Con Python 3.14 falla: `glcontext` no publica wheels y quiere Visual Studio.
* `ffmpeg` en el PATH (para armar el mp4).
* `g++` en el PATH, solo para la verificacion contra el C++. Sin el, el script
  igual corre las traducciones y avisa que no pudo comparar.
* LaTeX **no** hace falta: las escenas usan `Text`/`Paragraph`, nunca
  `MathTex`.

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

* **Rama**: `animaciones`. No toca el codigo del contest: los `.cpp` y los
  `.in` quedan como estaban, y al lado aparecen `solucion.py` y `animacion.py`.
* **Una carpeta por problema, un entorno para todos**: primero todo vivia en
  una carpeta `animaciones/` aparte, justamente para compartir el `.venv`.
  Terminamos moviendo cada animacion junto a su problema y dejando el proyecto
  `uv` en la raiz, que da las dos cosas: el archivo al lado del `.cpp` que
  explica, y un solo entorno.
* **Python 3.12, no 3.14**: `uv add manim` con 3.14 intento compilar
  `glcontext` desde el sdist y murio con "Unable to find a compatible Visual
  Studio installation". Fijar 3.12 (`uv python pin 3.12`) resuelve: hay wheels.
* **Estilo compartido antes que la primera animacion**: `comun/estilo.py` se
  escribio pensando en las 10, no solo en A. Si algo del estilo no gusta, se
  cambia una vez y se re-renderiza todo.
* **Un sub-agente por problema**: A se hizo a mano, iterando con el usuario
  hasta encontrar el formato; los otros nueve los escribio un agente cada uno,
  en paralelo, con A y `comun/estilo.py` como plantilla y la obligacion de
  verificar la traduccion contra el C++ y de revisar frames del render antes de
  darse por terminados.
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
    glifo de check, para no depender de que la fuente lo tenga.
* **El enunciado completo va antes de la explicacion** (pedido explicito): dos
  paginas de texto plano. Para no convertir el video en una diapositiva de 45
  segundos, el tiempo en pantalla va a ritmo de lectura rapida (~360 palabras
  por minuto) y se avisa al pie que se puede pausar.
* **Ojo con los ejemplos**: el cuaderno trae como ejemplo 2 de A la entrada
  `3 1 2`, pero `A/A2.in` del repo tiene `3 2 1` (las dos dan `+`). La pagina
  del enunciado muestra los ejemplos oficiales; la traza ejecuta los `.in` del
  repo, y por eso cada caso se rotula con el nombre del archivo.
* **Los `.exe` del contest no sirven como referencia**: `A.exe` imprime un
  `DBG(se)` que ya no existe en `A.cpp`. El script compila los `.cpp` de nuevo.
* **`--disable_caching`**: mientras se itera, el cache de Manim confunde mas de
  lo que ahorra.
