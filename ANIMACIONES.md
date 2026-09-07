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
* **`tilde_ok()` y `cruz()`**: el tilde verde y la X roja, dibujados con
  `Line` en vez de con glifos, para no depender de que la fuente los tenga.

## Una metafora visual por problema

Lo que no esta en `comun/` es justamente lo que hace distinto a cada video: el
dibujo que vuelve *obvia* la observacion clave. Cada uno vive como `VGroup`
local en su `animacion.py`.

| | Metafora | Que hace evidente |
|---|---|---|
| A | linea de tiempo de 0 a 5 horas con un marcador en la mitad | de que lado del punto medio cae el instante |
| B | cinta de casilleros con una ventana de 5 celdas que se desliza | que el algoritmo es literalmente ese recorrido; verde = encaja, cruz roja = descarte |
| C | dos filas de chips (Agustin arriba, Brian abajo) con un "techo" que se barre de derecha a izquierda | que el techo es el minimo por sufijo, y que la respuesta es `min(valor_i, techo_i)` |
| F | escalera de cuadraditos rebanada en capas horizontales, cada capa un camino minimo en la red | que `f` es concava (minimo de lineales), asi que ninguna mezcla mejora la mejor capa pura |
| I | una torre de bloques por jugador, que crece con cada ronda ganada | de un vistazo, si el maximo es unico (campeon) o compartido (empate) |
| J | un color por caracter y un triangulo de celdas (una por intervalo) que se prenden verde o rojo | el testigo del DP: la primera ficha se va con dos socios y el hueco del medio se vacia solo |
| K | cada ruedita como un reloj de 9 horas con una aguja que rota | que girar al derecho y al reves difiere en `2d`, y que 2 es invertible mod 9 (`d = 5R`) |
| L | huecos del album arriba, tira del pack abajo, flechas de pegado entre medio | que pegar en huecos crecientes obliga a leer en orden, asi que **las flechas no pueden cruzarse** |
| M | hilera de barriles en la ladera + el segment tree arriba, cada nodo rotulado con la capacidad libre | que "los barriles 1 a 6" son solo dos bloques, y como el lazy se parte al bajar |
| N | dos "semillas" (par e impar) y una fila de `N-2` celdas verdes/grises | que una ventana de 3 es palindromo sii `s[i]==s[i+2]`, asi que las paridades son independientes |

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

### La ronda de revision (C, F, J)

Con los diez videos hechos, mirarlos completos encontro tres agujeros que la
revision por frames no podia encontrar: los frames verifican el **layout**, no
el **argumento**.

* **C - faltaba justificar por que el juego se reduce a dos jugadas.** El video
  pasaba directo a "Agustin se planta en i y Brian le pone un techo". El
  argumento natural es que cada jugada *pisa* el puntaje, asi que de las
  jugadas de un mismo jugador solo la ultima deja huella y las anteriores se
  podian haber jugado directo. **Ojo que asi no cierra para Brian**: el indice
  es compartido, y adelantarlo tambien le recorta las opciones a Agustin, asi
  que no es un intercambio gratis. Lo que si vale: una vez que Agustin se
  planta en `i`, todo lo anterior quedo pisado y solo importa el sufijo
  `(i, N]`. Vale la pena el matiz - el argumento corto es lindo y es falso.
* **F - "mezclar capas" no estaba definido en ningun lado**, y encima el video
  decia solo la mitad del argumento. Una mezcla es dos o mas coeficientes
  positivos (la escalera de la mezcla es la suma de las de sus capas). Y hacen
  falta las dos mitades: (1) `f` concava da
  `f(sum ai*capa_i) >= sum ai*f(capa_i)`, o sea mezclar solo puede *subir* el
  numerador; (2) el denominador es **exactamente** lineal, asi que el cociente
  de la mezcla es una *mediante* de los cocientes puros, y una mediante nunca
  cae por debajo del mas chico. Sin la segunda, el argumento no concluye nada.
* **J - faltaba el bitset, que es el punto de la solucion.** El DP es
  `O(N^4)` a mano; las mascaras dividen por el tamanio de palabra. Y de paso
  **el docstring tenia mal la complejidad**: decia `O(N^3/64)` cuando son
  `O(N^2)` intervalos por `O(N)` candidatos `i` por `O(N/64)` palabras, o sea
  `O(N^4/64)`. La cota es floja (midiendo el conteo real de intersecciones
  crece como ~`N^2.2`, porque el `break` corta en el primer testigo), pero el
  peor caso es `N^4/64`. Con `N <= 999` eso es del orden de `10^12` pasos sin
  bitset, que es justo por que hace falta.

Moraleja: la revision por frames encuentra solapamientos y texto cortado, pero
un video puede estar impecable de layout y saltearse el paso que hace que el
algoritmo sea correcto. Eso solo lo encuentra alguien que mire el video
entero preguntandose "y por que?".

### La segunda ronda de revision (C, L, M)

Otra pasada mirando los videos terminados. Esta vez los tres hallazgos fueron
de naturaleza distinta entre si, y ninguno lo habia encontrado la revision por
frames de los agentes que los hicieron.

* **C - problemas visuales, y la equis tardo cinco intentos.** El defecto era
  el tachado del puntaje en la reduccion a dos jugadas, y cada candidato creaba
  una falla nueva: al costado no entra (la carta mide 2.2 de ancho y ahi esta
  la flecha de turno); centrada y grande, la equis se subia a la linea
  `avanza a N` de arriba; centrada y chica caia sobre el `=` en vez del numero;
  centrada en el ultimo glifo tapaba el digito **entero**, o sea borraba
  justo el dato que el espectador tiene que comparar; y una linea gruesa con el
  texto atenuado dejaba el numero ilegible. Quedo un **tachado fino
  (`width=2`) sobre el puntaje a opacidad plena**: el que se apaga es el marco
  de la carta. Regla general que ya nos morfio tiempo dos veces:
  **atenuar un texto y dibujarle algo encima lo vuelve ilegible; si tachas un
  numero, dejalo legible.** De paso, los dos arcos "podia ir derecho" salian
  antes de su epigrafe, asi que pasaban mas de un segundo en pantalla bajo la
  frase del paso anterior: primero el texto, despues el dibujo.
* **L - "explicar que hace" no es "mostrar el codigo".** Faltaba la funcion
  `elegir`, y mi primer brief pidio explicar *que hace* (para no renumerar los
  indices `L_*` del panel grande). Salio un beat visual correcto y el reclamo
  siguio igual: lo que faltaba era **el codigo definido e implementado**. Se
  arreglo con un `PanelCodigo` aparte con el cuerpo real de `_elegir`.
  Y ahi aparecio el segundo problema: con `ancho=4.5` y la linea
  `return posiciones[j] if j < len(posiciones) else None` (58 caracteres), el
  `scale_to_fit_width` achicaba la fuente hasta hacerla ilegible. Se subio a
  `ancho=6.0` y se renombro el parametro a `pos` -- 46 caracteres, ~1.7x mas
  grande. **El agente habia reportado 20 frames revisados y no lo marco**: la
  revision por frames encuentra lo que uno fue a buscar, no lo que no sabia
  que podia fallar.
* **M - cada nodo del segment tree guarda cuatro cosas, no una.** El video
  mostraba un valor agregado por nodo. Pero en `ArbolDeBarriles` cada posicion
  lleva `cap[i]` (capacidad total del subarbol, fija), `suma[i]` (vino
  presente), `lz_llenar[i]` (litros pendientes) y `lz_borrar[i]` (el flag
  "vaciate primero"). Y las tres reglas que las ligan son el problema entero:
  `_total(i)` **descarta** el `suma` viejo cuando `lz_borrar` esta prendido;
  `_aplicar` **compone** (llenar se suma, borrar reemplaza); y `_bajar`
  reparte los litros **primero al hijo derecho** hasta su `libre_der`, que a
  su vez se calcula distinto segun si baja un borrar o no. Con un solo numero
  por nodo eso no se puede contar. Rediseniar el nodo cambia su geometria de
  raiz, asi que corte el agente que ya estaba corriendo con la version de un
  campo en vez de parchearle encima -- pero le conserve las clases
  (`ArbolChico`, `ArbolSegmentos`, `bajar_lazy`) y las aserciones contra el
  arbol real, que estaban bien.

Y al hacerlo aparecieron tres defectos mas, los tres encontrados mirando
frames a mano despues de que el agente reportara "listo":

* **La coordenada vieja, por tercera vez.** `y_total[i]` se guardaba en
  `__init__` como una `y` **absoluta**, o sea antes del `move_to` que ubica el
  arbol. El texto original se movia con el grupo, pero cada
  `Transform(..., _texto_total(...))` creaba el numero nuevo en la coordenada
  vieja: los totales de los nodos internos aterrizaban en `y = -0.30` y los de
  las hojas en `y = -1.36`, o sea afuera de su caja, flotando en los huecos
  entre nodos. Ya nos habia pasado en I (`TorresPuntaje` cacheaba las x de las
  columnas) y en J (coordenadas locales mezcladas con absolutas). **La regla
  general, ahora si:** una clase que se va a mover no guarda coordenadas
  calculadas en `__init__`; guarda **offsets** y lee el mobject vivo
  (`self.cajas[i].get_center()`) en el momento de dibujar.
* **`Indicate` sobre una caja con relleno la deja ilegible.** `resaltar` hacia
  `Indicate(caja, color=DESTACADO)`, que pinta el **relleno** entero de
  amarillo; encima de ese amarillo el `cap` (TENUE) y el `suma` (TINTA) del
  nodo no se leian -- justo los numeros que el flash esta seniando. Ahora el
  flash es solo del **borde** (`set_stroke(color, width=5)` y vuelta).
* **El paso de los badges salia del ancho del badge equivocado.** Con dos
  pastillas en una hoja (`+3` y `vaciar`), el paso se calculaba con el ancho de
  *cada* una; como `vaciar` es mas ancha que `+3`, la segunda se le metia
  encima a la primera. Sale del ancho de la mas ancha de la fila.

Y una de consistencia: el `vaciar` que **baja** del padre tenia que tachar la
suma del hijo igual que el que se aplica directo. Sin eso quedaban tres hojas
con `vaciar` y solo una con la suma tachada, y esa diferencia no significaba
nada. El tachado salio a un helper (`_tachon`) que ahora usan los dos caminos.

Dos cosas de proceso:

* **La receta de los `partial_movie_files` corruptos.** El render final de
  1080p60 se murio en la N y el reintento fallo con
  `FileNotFoundError: ... partial_movie_file_list.txt`. El render matado deja
  el directorio a medio escribir; hay que borrarlo a mano
  (`rm -rf media/videos/animacion/1080p60/partial_movie_files/Problema<L>`) y
  volver a renderizar. Ahora esta en el brief de todos los agentes.
* **`SendMessage` no siempre existe.** No se pudo retomar el agente de L ya
  terminado para pedirle el codigo real; hubo que lanzar uno nuevo con el brief
  corregido. O sea: **el brief es la unica oportunidad**, y un brief con una
  restriccion equivocada ("no toques el panel") produce trabajo correcto que
  no sirve.

### Lo que aparecio al hacer los otros nueve

* **Dos variantes mas del clasico "`.move_to()` deja los hijos atras"**:
  * en I, `TorresPuntaje` guardaba las coordenadas x de las columnas en una
    lista calculada en `__init__`; al mover el grupo, los bloques que se
    agregaban despues se ubicaban con datos obsoletos. Se arreglo leyendo
    `base.get_center()` en el momento de apilar.
  * en J, `Piramide.x_de()` devolvia coordenadas **locales** y `y_fichas()`
    absolutas; mezclarlas dibujaba los arcos encima del panel de codigo. Regla:
    si una clase expone posiciones, que sean todas del mismo sistema.
* **El resaltador tapaba la linea de abajo**: el alto era
  `primera.height + 0.18`, y ese margen fijo no acompania al
  `scale_to_fit_width` del panel, asi que cuanto mas codigo entraba mas se
  pasaba: con las 23 lineas de M cubria dos lineas a la vez. Ahora sale de la
  **mediana del paso real entre lineas**, asi que escala solo. Lo encontro L
  primero y lo parcheo local; el arreglo termino en `comun/estilo.py`.
* **Reset de variables al empezar cada caso** (F, L, M): igual que
  `terminal.limpiar()`, el `PanelVariables` arrastra los valores del caso
  anterior si no se limpia.
* **Cuando el codigo no cabe, no se encoge: se recorta**. L son 80 lineas de
  C++ con macros y M son 125; en pantalla van 18 y 23 respectivamente (solo la
  funcion central), y el resto se cuenta con dibujos. Achicar la tipografia
  hasta que entre todo hace el video ilegible.
* **`TablaEjemplos` no sirve para entradas multilinea**: F comprimio cada caso
  con `|` como separador (aclarado en la cabecera) y M la reemplazo por dos
  `Paragraph` en columnas, porque su ejemplo tiene 9 lineas.
* **`bitset` de C++ -> enteros grandes de Python** (J): `dpT[R] |= (1 << L) >> 1`
  da 0 justo para `L = 0`, lo que elimina el `if(L)` del C++.
* **Verificacion mas alla de los `.in`**: J corrio un stress contra fuerza
  bruta (1600 cadenas, 0 diferencias), L 500 casos random contra el C++ recien
  compilado, y M dejo la salida completa `assert`-eada en la escena. Los `.in`
  de ejemplo son pocos; si la traduccion tiene alguna sutileza, conviene el
  stress.
* **Mas discrepancias de datos**: `N4.in` (`1 0 26`) y `L3.in` (`1 9 / 9`) no
  son ejemplos del cuaderno, son casos extra del repo. Por eso cada caso se
  rotula con el nombre del archivo, no con "ejemplo 3".
* **Tropiezo de orquestacion**: dos agentes mandaron su render con
  `run_in_background` y se quedaron esperando una notificacion que nunca les
  iba a llegar. El brief ahora dice explicitamente que el render va en primer
  plano. Uno de los "cerradores" que lance para rescatarlos hubo que matarlo
  con `TaskStop` para que no editara el mismo archivo en paralelo con el
  agente original, que termino solo.
* **Lo que estaba duplicado** (pase de DRY al final, ya hecho): `tilde_ok()`
  estaba **byte por byte en los diez archivos** - venia de A, donde se habia
  definido local, y cada agente la copio con la plantilla. La cruz roja
  aparecio en cuatro variantes (`cruz_no()` en B, I y J con tamanios y grosores
  distintos, `cruz()` parametrizada en L). Las dos viven ahora en
  `comun/estilo.py`, y `asignar_varias` de L paso a ser
  `PanelVariables.asignar_muchas`. Moraleja para la proxima: si la plantilla
  define un helper local, va a terminar en los diez archivos.
* **El reemplazo mecanico de `cruz_no()` por `cruz()` dejo un bug**: en J habia
  una variable local llamada `cruz`, asi que quedo `cruz = cruz(tam=0.16)` y la
  variable pisaba a la funcion importada. Lo agarro `ruff` con `F823`
  ("referenced before assignment"), no el render. Vale la pena pasar
  `uvx ruff check --select F,E9` despues de un search-and-replace asi.
* Ojo con `HileraBarriles` de M: **no se puede escalar** (los offsets de
  rotulos estan en unidades sin escalar), solo reubicar con
  `posicionar(x, y_suelo)`.
* **Los borradores y los finales no comparten linea de tiempo**: a 15 fps una
  animacion de 0.32 s se redondea a 5 frames (0.333 s) y a 60 fps a 19
  (0.317 s). Sobre cientos de animaciones eso corre varios segundos, asi que un
  frame del borrador en el segundo 120 no muestra lo mismo que el final en el
  segundo 120.
