# TAP 2026 - soluciones y animaciones

Las soluciones que mande en el contest, cada una traducida a Python y explicada
en un video estilo 3blue1brown hecho con [Manim](https://www.manim.community/).

* **Que hay en cada video, la metafora de cada problema y la bitacora de
  decisiones**: [`ANIMACIONES.md`](ANIMACIONES.md).
* **Como se hace una animacion nueva**: este archivo.

```
A/A.cpp          la solucion del contest, tal cual se envio
A/A1.in ...      los casos de ejemplo
A/solucion.py    la misma solucion traducida a Python
A/animacion.py   la animacion que la explica (escena ProblemaA)
comun/estilo.py  el lenguaje visual compartido por las diez
renderizar_animaciones.py   verifica las traducciones y renderiza todo
```

## Preparar el entorno

`uv` arma el entorno solo la primera vez que se corre algo; no hay que crear
nada a mano.

```bash
uv sync
```

Hace falta, ademas de `uv`:

* **`ffmpeg`** en el PATH, para armar el mp4.
* **`g++`** en el PATH, solo para verificar la traduccion contra el C++.
* **Python 3.12** (`.python-version` lo fija y `uv` lo instala). Con 3.14 falla:
  `glcontext` no publica wheels y quiere Visual Studio.
* **LaTeX no hace falta.** Las escenas usan `Text` y `Paragraph`, nunca
  `MathTex`, justamente para no depender de una instalacion de LaTeX.

## La receta, paso a paso

### 1. Traducir la solucion a Python

`<L>/solucion.py` lee de `stdin` y escribe en `stdout` igual que el `.cpp`. La
traduccion es literal a proposito: la animacion va a mostrar *este* codigo, asi
que tiene que leerse bien -- nombres en castellano, una idea por linea, sin
trucos de una sola linea.

Si el problema no estaba antes en el repo, agregar su letra a la lista
`PROBLEMAS` de `renderizar_animaciones.py`: el script rechaza cualquier letra
que no este ahi.

Verificar contra el C++ antes de dibujar nada:

```bash
python renderizar_animaciones.py --verificar L
```

Eso **compila `<L>/<L>.cpp` de cero** y compara token a token contra
`<L>/solucion.py` en cada `.in`. No usa los `.exe` que quedaron del contest:
estan desactualizados.

### 2. Elegir la metafora visual

Es el paso que decide si el video sirve. La pregunta no es "como dibujo el
algoritmo" sino **cual es la observacion clave, y que dibujo la vuelve obvia**.
Un ejemplo: en L la clave es que las flechas de pegado no pueden cruzarse; en
K, que girar al derecho y al reves difiere en `2d`. La tabla de
[`ANIMACIONES.md`](ANIMACIONES.md) tiene las diez, y sirve de referencia de "a
que altura apuntar".

La metafora vive como `VGroup` local en el `animacion.py` del problema. Lo
compartido -- paleta, paneles, portada -- ya esta en `comun/estilo.py`, y no se
toca para un problema nuevo: si algo parece que hay que cambiar ahi, cambia
para las diez.

### 3. Escribir `<L>/animacion.py`

Siempre la misma estructura de seis beats: portada, enunciado completo, la
idea, el tablero, los casos, el cierre.

```python
"""Animacion del Problema L - "<nombre>" (TAP 2026).

Render:
    uv run manim render -qh L/animacion.py ProblemaL
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from manim import FadeIn, FadeOut, Scene, VGroup, Write  # noqa: E402

from comun.estilo import (  # noqa: E402
    PanelCodigo,
    PanelVariables,
    Terminal,
    configurar,
    portada,
)

configurar()   # paleta y tipografias: va a nivel de modulo

CASOS = [("L1.in", ..., "salida esperada")]


class ProblemaL(Scene):
    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.armar_tablero()
        for archivo, entrada, esperado in CASOS:
            self.correr_caso(archivo, entrada, esperado)
        self.cerrar()
```

Cada beat es un metodo aparte. Dos convenciones que valen la pena:

* **La salida esperada se `assert`-ea dentro de la escena.** Si la traduccion a
  Python se rompe, el render falla en vez de mentir en pantalla.
* **Primero el epigrafe, despues el dibujo.** Si el dibujo entra antes que su
  texto, pasa un segundo largo en pantalla bajo la frase del paso anterior.

Lo que ofrece `comun/estilo.py`:

| | Para que |
|---|---|
| `portada(letra, nombre, idea)` | la placa de titulo |
| `PaginaEnunciado` | el enunciado completo, con el tiempo en pantalla calculado por `tiempo_de_lectura()` |
| `TablaEjemplos` | los casos del enunciado, entrada -> salida |
| `PanelCodigo` | el codigo en una ventana, con resaltador; `panel.ir_a(escena, n)` |
| `PanelVariables` | tabla `nombre = valor`; `vars.asignar(escena, "t", 3723)` |
| `Terminal` | la cajita de entrada / salida del caso |
| `tilde_ok()`, `cruz()` | el tilde y la equis, dibujados con `Line` para no depender de la fuente |
| `desvanecer_todo(escena, *excepto)` | limpiar la pantalla entre beats |

Antes de renderizar, lint:

```bash
uvx ruff check --select F,E9 L/animacion.py
```

(`ruff` no esta en el entorno; `uvx` lo baja al vuelo. Pyright, en cambio, no
ve el `.venv` de la raiz y reporta `Import "manim" could not be resolved` mas
diagnosticos que a veces son directamente viejos: verificar el numero de linea
antes de creerle.)

### 4. Renderizar el borrador

```bash
uv run manim render -ql --disable_caching L/animacion.py ProblemaL
```

480p15, sale en `media/videos/animacion/480p15/ProblemaL.mp4`. `-ql` para
iterar; el final es con el script.

Si un render se corta a la mitad (Ctrl-C, o se cae la maquina), Manim deja
cortes parciales que envenenan el siguiente intento. Se borran:

```bash
rm -rf media/videos/animacion/480p15/partial_movie_files/ProblemaL
```

### 5. Revisar por frames -- el paso que de verdad encuentra los defectos

**Mirar el video, no confiar en que el codigo dice lo correcto.** Todos los
defectos reales de esta serie aparecieron abriendo un frame; ninguno lo
encontro una relectura del codigo. Duracion primero, despues el frame:

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 media/videos/animacion/480p15/ProblemaL.mp4
```

```bash
ffmpeg -v error -ss 42 -i media/videos/animacion/480p15/ProblemaL.mp4 -frames:v 1 -y media/frame-L-042.png
```

Y abrir el PNG (`media/` esta en `.gitignore`, asi que los frames de trabajo
no molestan). Conviene sacar uno por beat, no uno cada tantos segundos: los
beats duran distinto y lo que falla es la composicion de un beat.

Reglas que salieron a costo de tiempo, todas en la bitacora:

* **Si tachas un numero, dejalo legible.** Atenuar un texto *y* dibujarle algo
  encima lo vuelve ilegible. Lo que se apaga es el marco, no el dato. Este
  defecto aparecio dos veces (C y M) porque la segunda vez no estaba en el
  brief, solo en la bitacora.
* **El marco de Manim mide 14.22 x 8 unidades.** A 480p15 el frame es 854x480,
  o sea 1 unidad ~ 60 px: alcanza para calcular si algo entra, antes de
  renderizar.
* **`scale_to_fit_width` no avisa cuando el resultado es ilegible.** Una linea
  de codigo de 58 caracteres en un `PanelCodigo` de `ancho=4.5` sale
  microscopica. Acortar la linea o ensanchar el panel.
* **Cuidado con lo que crece hacia abajo.** Badges apilados, epigrafes de
  cuatro renglones: dos cosas correctas por separado se pisan cuando coinciden.
* **Los timestamps no se transfieren entre el borrador y el final.** 480p15 y
  1080p60 redondean distinto y las duraciones difieren por segundos. Para
  chequear el corte final, sacar el frame del 1080p60.

### 6. Render final y commit

```bash
python renderizar_animaciones.py
```

Verifica las diez traducciones contra el C++ y renderiza las diez en 1080p60
(`media/videos/animacion/1080p60/`). Para una sola:
`python renderizar_animaciones.py L`. Borrador de todas: `-b`.

**Los videos no se versionan** -- `media/` esta en `.gitignore` y se regenera
con el script. Se commitean `solucion.py`, `animacion.py` y, si el video cambio
por una decision que valga contar, el parrafo en `ANIMACIONES.md`.

## Si algo se rompe

| Sintoma | Causa |
|---|---|
| `glcontext` quiere Visual Studio | Python != 3.12; `uv python pin 3.12` |
| El render arranca con basura visual | cortes parciales de un render matado (ver paso 4) |
| `Import "manim" could not be resolved` | Pyright no ve el `.venv` de la raiz; `uvx ruff` es el lint que manda |
| La verificacion pasa pero el video muestra otra cosa | los `.exe` del contest estan viejos; el script compila de cero, no los usa |
| El mp4 no se arma | falta `ffmpeg` en el PATH |
