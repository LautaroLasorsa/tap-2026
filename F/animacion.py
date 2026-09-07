"""Animacion del Problema F - "Flujo de mensajes" (TAP 2026).

Render:
    uv run manim render -qh F/animacion.py ProblemaF
"""

from __future__ import annotations

import heapq
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
from manim import (  # noqa: E402
    BLACK,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Circumscribe,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    Line,
    Rectangle,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
)

from comun.estilo import (  # noqa: E402
    ACENTO,
    ACENTO_2,
    DESTACADO,
    FONDO,
    FUENTE_MONO,
    FUENTE_TEXTO,
    NEGATIVO,
    POSITIVO,
    TENUE,
    TINTA,
    PaginaEnunciado,
    PanelCodigo,
    PanelVariables,
    TablaEjemplos,
    configurar,
    cruz,
    desvanecer_todo,
    portada,
    subtitulo,
    tiempo_de_lectura,
    tilde_ok,
    titulo,
)

configurar()

CODIGO = """def costo(lev):          # aristas i >= lev cuestan 1
    d = [-1] * n
    d[0] = 0
    dq = deque([0])
    while dq:
        u = dq.popleft()
        for v, i in g[u]:
            dd = d[u] + (i >= lev)
            if d[v] != -1 and d[v] <= dd:
                continue
            d[v] = dd
            if i >= lev:
                dq.append(v)      # cara: al fondo
            else:
                dq.appendleft(v)  # gratis: al frente
    return d[n - 1]

c = [costo(lev) for lev in range(m)]

for k in range(1, m + 1):
    inf = min(c[i] / (k - i) for i in range(k))
    print(f"{inf:.20f}")"""

# Indices (0-based) de las lineas del panel de codigo.
L_DEF = 0
L_WHILE = 4
L_DD = 7
L_CARA = 11
L_RETURN = 15
L_COSTOS = 17
L_FOR_K = 19
L_MIN = 20
L_PRINT = 21

# (archivo, N, aristas 1-indexadas, posiciones de dibujo, salida esperada)
CASOS = [
    (
        "F1.in",
        4,
        [(1, 2), (2, 3), (3, 1), (2, 4)],
        [(-1.35, 0.05), (0.05, 0.75), (0.05, -0.85), (1.45, 0.15)],
        [2.0, 1.0, 0.5, 1.0 / 3.0],
    ),
    (
        "F2.in",
        2,
        [(1, 2)],
        [(-0.9, 0.0), (0.9, 0.0)],
        [1.0],
    ),
]

COLORES_CAPA = [ACENTO, ACENTO_2, DESTACADO, POSITIVO]

# Enunciado tal cual aparece en el cuaderno de problemas, para quien quiera
# leerlo antes de que empecemos a explicarlo.
ENUNCIADO = [
    (
        None,
        "Lautaro está a cargo de la TUP (Transmisora Única Presidencial), que transmite "
        "mensajes confidenciales entre el gobierno de su país y el del país vecino. Cuenta "
        "con una red de N estaciones numeradas de 1 a N: la 1 es la de su gobierno y la N "
        "la del vecino.",
    ),
    (
        None,
        "Hay M enlaces bidireccionales; el i-ésimo une las estaciones Ai y Bi con una "
        "demora de wi segundos. Los enlaces ya están tendidos, pero las demoras no: por "
        "seguridad deben ser enteras y no decrecientes, 1 <= w1 <= w2 <= ... <= wM.",
    ),
    (
        None,
        "El coeficiente de eficiencia depende de un parámetro k entre 1 y M, y vale "
        "f(w1, ..., wM) / (w1 + ... + wk), donde f es el tiempo mínimo para mandar un "
        "mensaje de la estación 1 a la N con esas demoras.",
    ),
    (
        None,
        "Para cada k con 1 <= k <= M hay que dar el ínfimo del coeficiente sobre todas las "
        "demoras válidas. El ínfimo de un conjunto S es el mayor c tal que x >= c para todo "
        "x en S: el ínfimo de {1, 1/2, 1/3, ...} es 0.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "La primera línea contiene dos enteros N y M (2 <= N <= 5000, 1 <= M <= 5000). La "
        "i-ésima de las siguientes M líneas contiene Ai y Bi, las estaciones que conecta el "
        "i-ésimo enlace. Las estaciones 1 y N están conectadas.",
    ),
    (
        "Salida",
        "M líneas: la i-ésima es el ínfimo del coeficiente de eficiencia para k = i. Se "
        "acepta un error relativo o absoluto menor o igual a 10^-6.",
    ),
]

EJEMPLOS_ENUNCIADO = [
    ("4 4 | 1 2 | 2 3 | 3 1 | 2 4", "2 | 1 | 0.5 | 0.3333333"),
    ("2 1 | 1 2", "1"),
]


def mejor_camino(n: int, aristas: list[tuple[int, int]], nivel: int):
    """Camino de 1 a N con la menor cantidad de enlaces de indice >= `nivel`.

    Es el mismo numero que calcula la BFS 0-1 de la solucion; aca se usa
    Dijkstra solo porque hace falta reconstruir el camino para dibujarlo.
    """
    g: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for indice, (a, b) in enumerate(aristas):
        g[a - 1].append((b - 1, indice))
        g[b - 1].append((a - 1, indice))

    infinito = float("inf")
    d = [infinito] * n
    padre: list[tuple[int, int] | None] = [None] * n
    d[0] = 0
    pila = [(0, 0)]
    while pila:
        du, u = heapq.heappop(pila)
        if du > d[u]:
            continue
        for v, indice in g[u]:
            paso = du + (1 if indice >= nivel else 0)
            if paso < d[v]:
                d[v] = paso
                padre[v] = (u, indice)
                heapq.heappush(pila, (paso, v))

    camino: list[int] = []
    v = n - 1
    while padre[v] is not None:
        u, indice = padre[v]
        camino.append(indice)
        v = u
    return int(d[n - 1]), list(reversed(camino))


def linea_texto(texto: str, tam: float = 26, ancho_max: float = 12.9) -> Text:
    """Un subtitulo que nunca se sale por los costados de la pantalla."""
    txt = subtitulo(texto, tam=tam)
    if txt.width > ancho_max:
        txt.scale_to_fit_width(ancho_max)
    return txt


def linea_mono(
    texto: str, tam: float = 24, color=TINTA, ancho_max: float = 12.9
) -> Text:
    """Lo mismo que `linea_texto`, con la fuente de ancho fijo."""
    txt = Text(texto, font=FUENTE_MONO, color=color, font_size=tam)
    if txt.width > ancho_max:
        txt.scale_to_fit_width(ancho_max)
    return txt


def fraccion(arriba: str, abajo: str, color=TINTA, tam: float = 26) -> VGroup:
    """Una fraccion dibujada a mano: numerador, raya horizontal y denominador."""
    num = Text(arriba, font=FUENTE_MONO, color=color, font_size=tam)
    den = Text(abajo, font=FUENTE_MONO, color=color, font_size=tam)
    ancho = max(num.width, den.width) + 0.18
    raya = Line([-ancho / 2, 0, 0], [ancho / 2, 0, 0], color=color, stroke_width=3)
    num.next_to(raya, UP, buff=0.10)
    den.next_to(raya, DOWN, buff=0.10)
    return VGroup(raya, num, den)


class RectaValores(VGroup):
    """Recta numerica horizontal para comparar cocientes.

    Todo se agrega mientras la recta esta en el origen; recien despues se mueve
    el grupo entero (si no, las coordenadas de las marcas quedarian corridas).
    """

    def __init__(self, minimo: float, maximo: float, largo: float = 10.0):
        super().__init__()
        self.minimo = minimo
        self.maximo = maximo
        self.largo = largo
        self.eje = Line(
            [-largo / 2, 0, 0], [largo / 2, 0, 0], color=TENUE, stroke_width=3
        )
        self.add(self.eje)

    def x_de(self, valor: float) -> float:
        proporcion = (valor - self.minimo) / (self.maximo - self.minimo)
        return -self.largo / 2 + proporcion * self.largo

    def punto(self, valor: float):
        return np.array([self.x_de(valor), 0.0, 0.0])

    def agregar_zona(self, desde: float, hasta: float, color, alto: float = 0.44):
        """Una franja de fondo entre dos valores."""
        izq, der = self.x_de(desde), self.x_de(hasta)
        franja = Rectangle(width=der - izq, height=alto, stroke_width=0)
        franja.set_fill(color, opacity=0.14)
        franja.move_to([(izq + der) / 2, 0, 0])
        self.add(franja)
        return franja

    def agregar_tramo(self, desde: float, hasta: float, color):
        """El segmento entre dos valores, resaltado."""
        tramo = Line(self.punto(desde), self.punto(hasta), color=color, stroke_width=9)
        tramo.set_stroke(opacity=0.5)
        self.add(tramo)
        return tramo

    def agregar_marca(self, valor: float, color, etiqueta: str) -> VGroup:
        """Un punto sobre la recta con su valor escrito abajo."""
        punto = Dot(self.punto(valor), color=color, radius=0.085)
        texto = Text(etiqueta, font=FUENTE_MONO, color=color, font_size=20)
        texto.move_to([self.x_de(valor), -0.42, 0])
        marca = VGroup(punto, texto)
        self.add(marca)
        return marca


class Red(VGroup):
    """La red de estaciones: nodos numerados y enlaces rotulados w1, w2, ..."""

    def __init__(
        self,
        n: int,
        aristas: list[tuple[int, int]],
        posiciones: list[tuple[float, float]],
        radio: float = 0.27,
        tam: float = 22,
    ):
        super().__init__()
        self.n = n
        self.aristas = aristas
        self.radio = radio

        centros = [np.array([x, y, 0.0]) for x, y in posiciones]
        self.lineas = VGroup()
        self.rotulos = VGroup()
        for indice, (a, b) in enumerate(aristas):
            p, q = centros[a - 1], centros[b - 1]
            linea = Line(p, q, color=TENUE, stroke_width=4, buff=radio)
            direccion = (q - p) / np.linalg.norm(q - p)
            normal = np.array([-direccion[1], direccion[0], 0.0])
            rotulo = Text(
                f"w{indice + 1}", font=FUENTE_MONO, color=TENUE, font_size=tam - 4
            )
            rotulo.move_to((p + q) / 2 + normal * 0.32)
            self.lineas.add(linea)
            self.rotulos.add(rotulo)

        self.nodos = VGroup()
        for numero, centro in enumerate(centros, start=1):
            circulo = Circle(radius=radio, color=TENUE, stroke_width=3)
            circulo.set_fill(FONDO, opacity=1.0)
            circulo.move_to(centro)
            etiqueta = Text(
                str(numero), font=FUENTE_MONO, color=TINTA, font_size=tam
            ).move_to(centro)
            self.nodos.add(VGroup(circulo, etiqueta))

        # Todo dentro del VGroup: si no, mover la red deja los hijos atras.
        self.add(self.lineas, self.rotulos, self.nodos)

    def pintar_nivel(self, escena: Scene, nivel: int, tiempo: float = 0.5) -> None:
        """Verde y finito los enlaces gratis; rojo y grueso los que cuestan 1."""
        animaciones = []
        for indice, linea in enumerate(self.lineas):
            caro = indice >= nivel
            color = NEGATIVO if caro else ACENTO_2
            animaciones.append(
                linea.animate.set_stroke(color, width=6 if caro else 2.5)
            )
            animaciones.append(self.rotulos[indice].animate.set_color(color))
        escena.play(*animaciones, run_time=tiempo)

    def trazar(self, escena: Scene, camino: list[int], tiempo: float = 0.7) -> VGroup:
        """Dibuja el camino elegido por encima de los enlaces."""
        trazos = VGroup(
            *[
                self.lineas[indice].copy().set_stroke(DESTACADO, width=10, opacity=0.55)
                for indice in camino
            ]
        )
        escena.play(FadeIn(trazos), run_time=tiempo)
        return trazos


class Escalera(VGroup):
    """Las demoras w1..wM como cuadraditos apilados: una escalera no decreciente."""

    def __init__(
        self, alturas: list[int], lado: float = 0.55, color_desde: int = 0
    ):
        super().__init__()
        self.alturas = alturas
        self.lado = lado
        self.ancho = len(alturas)

        self.filas = VGroup()
        for nivel in range(max(alturas)):
            fila = VGroup()
            for posicion, altura in enumerate(alturas):
                if altura > nivel:
                    cuadro = Square(side_length=lado, stroke_color=TENUE, stroke_width=2)
                    color = COLORES_CAPA[(nivel + color_desde) % len(COLORES_CAPA)]
                    cuadro.set_fill(color, opacity=0.5)
                    cuadro.move_to([self.x_de(posicion), (nivel + 0.5) * lado, 0])
                    fila.add(cuadro)
            self.filas.add(fila)

        self.base = Line(
            [self.x_de(0) - lado * 0.7, 0, 0],
            [self.x_de(self.ancho - 1) + lado * 0.7, 0, 0],
            color=TENUE,
            stroke_width=3,
        )
        self.etiquetas = VGroup()
        for posicion in range(self.ancho):
            etiqueta = Text(
                f"w{posicion + 1}", font=FUENTE_MONO, color=TENUE, font_size=20
            )
            etiqueta.move_to([self.x_de(posicion), -0.3, 0])
            self.etiquetas.add(etiqueta)

        self.add(self.base, self.filas, self.etiquetas)

    def x_de(self, posicion: int) -> float:
        return (posicion - (self.ancho - 1) / 2) * self.lado

    def primera_posicion(self, nivel: int) -> int:
        """Indice (1-based) donde arranca el sufijo de la fila `nivel`."""
        return next(p for p, h in enumerate(self.alturas, start=1) if h > nivel)


class PanelSalida(VGroup):
    """Terminal con la entrada arriba y la salida creciendo linea por linea."""

    def __init__(self, ancho: float = 6.4, alto: float = 3.0):
        super().__init__()
        self.marco = Rectangle(
            width=ancho,
            height=alto,
            stroke_color=TENUE,
            stroke_width=1.5,
            fill_color=BLACK,
            fill_opacity=0.45,
        )
        self.marco.round_corners(0.12)

        self.rotulo_in = subtitulo("entrada", tam=17)
        self.rotulo_in.move_to(self.marco.get_left() + RIGHT * 0.78 + UP * 1.18)
        self.texto_in = self._hueco()
        self.rotulo_out = subtitulo("salida", tam=17)
        self.rotulo_out.move_to(self.marco.get_left() + RIGHT * 0.72 + UP * 0.76)
        self.lineas = VGroup()
        self.nota = Text(
            "(el programa las imprime con 20 decimales)",
            font=FUENTE_TEXTO,
            color=TENUE,
            font_size=15,
        )
        self.nota.move_to(self.marco.get_bottom() + UP * 0.24)

        self.add(
            self.marco,
            self.rotulo_in,
            self.rotulo_out,
            self.texto_in,
            self.lineas,
            self.nota,
        )

    def _hueco(self) -> Text:
        hueco = Text(" ", font=FUENTE_MONO, color=ACENTO, font_size=20)
        hueco.next_to(self.rotulo_in, RIGHT, buff=0.3)
        return hueco

    def _lugar(self, fila: int):
        return [
            self.marco.get_left()[0] + 0.55,
            self.marco.get_center()[1] + 0.42 - 0.34 * fila,
            0,
        ]

    def escribir_entrada(self, escena: Scene, texto: str, tiempo: float = 0.6) -> None:
        nuevo = Text(texto, font=FUENTE_MONO, color=ACENTO, font_size=20)
        nuevo.next_to(self.rotulo_in, RIGHT, buff=0.3)
        escena.play(FadeOut(self.texto_in), FadeIn(nuevo), run_time=tiempo)
        self.remove(self.texto_in)
        self.texto_in = nuevo
        self.add(nuevo)

    def agregar_linea(
        self, escena: Scene, texto: str, color=POSITIVO, tiempo: float = 0.5
    ) -> Text:
        linea = Text(texto, font=FUENTE_MONO, color=color, font_size=20)
        linea.move_to(self._lugar(len(self.lineas)), aligned_edge=LEFT)
        self.lineas.add(linea)
        escena.play(FadeIn(linea, shift=RIGHT * 0.2), run_time=tiempo)
        return linea

    def limpiar(self, escena: Scene, tiempo: float = 0.35) -> None:
        salen = [self.texto_in, *self.lineas]
        escena.play(*[FadeOut(m) for m in salen], run_time=tiempo)
        self.remove(self.texto_in)
        self.lineas.remove(*self.lineas)
        self.texto_in = self._hueco()
        self.add(self.texto_in)


class ProblemaF(Scene):
    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.armar_tablero()
        for archivo, n, aristas, posiciones, esperado in CASOS:
            self.correr_caso(archivo, n, aristas, posiciones, esperado)
        self.cerrar()

    # ------------------------------------------------------------------ #

    def presentar(self) -> None:
        placa = portada(
            "F",
            "Flujo de mensajes",
            "toda escalera se rebana en capas",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=0.9)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(0.9)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema F - Flujo de mensajes", ENUNCIADO)
        relato.mostrar(self)

        # Sin recortar cada parte por separado: se compone entera y despues se
        # escala una sola vez, para que toda la tipografia quede consistente.
        formato = PaginaEnunciado(
            "Entrada y salida", ENTRADA_SALIDA, alto_max=99, con_pista=False
        )
        tabla = TablaEjemplos(EJEMPLOS_ENUNCIADO, tam=22)
        rotulo_ej = Text(
            "Ejemplos  (| separa lineas)",
            font=FUENTE_TEXTO,
            weight="BOLD",
            color=ACENTO_2,
            font_size=24,
        )
        ejemplos = VGroup(rotulo_ej, tabla).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        pagina = VGroup(formato, ejemplos, formato.pista).arrange(
            DOWN, aligned_edge=LEFT, buff=0.6
        )
        if pagina.height > 6.6:
            pagina.scale_to_fit_height(6.6)
        if pagina.width > 12.6:
            pagina.scale_to_fit_width(12.6)
        pagina.move_to(ORIGIN)

        self.play(FadeIn(pagina, shift=UP * 0.2), run_time=0.9)
        self.wait(tiempo_de_lectura(formato.texto_plano) + 1.5)
        self.play(FadeOut(pagina), run_time=0.6)

    # ------------------------------------------------------------------ #

    def explicar_idea(self) -> None:
        cabecera = subtitulo(
            "Las demoras son enteras y no decrecientes:  1 <= w1 <= w2 <= ... <= wM",
            tam=28,
        ).to_edge(UP, buff=0.7)
        self.play(Write(cabecera), run_time=1.1)

        escalera = Escalera([1, 2, 3, 4]).move_to([0, -0.7, 0])
        self.play(Create(escalera.base), run_time=0.5)
        self.play(
            FadeIn(escalera.filas, shift=UP * 0.2, lag_ratio=0.2),
            FadeIn(escalera.etiquetas),
            run_time=1.2,
        )
        # Que en escena quede solo el grupo (si no, los hijos figuran dos veces
        # y despues cada uno recibe dos animaciones a la vez).
        self.remove(escalera.base, escalera.filas, escalera.etiquetas)
        self.add(escalera)
        self.wait(0.4)

        escala = subtitulo(
            "Escalar todas las demoras no cambia el coeficiente: importa solo la forma.",
            tam=26,
        ).next_to(cabecera, DOWN, buff=0.3)
        self.play(FadeIn(escala, shift=UP * 0.15), run_time=0.8)
        self.wait(0.7)
        self.play(FadeOut(escala), run_time=0.4)

        # 1) La escalera se rebana en capas: cada fila es un sufijo.
        rebanar = subtitulo(
            "Y toda escalera se rebana en capas planas: cada fila es un sufijo.", tam=26
        ).next_to(cabecera, DOWN, buff=0.3)
        self.play(FadeIn(rebanar, shift=UP * 0.15), run_time=0.8)

        self.play(escalera.animate.move_to([-3.6, -0.7, 0]), run_time=0.8)
        rotulos_capa = VGroup()
        movimientos = []
        for nivel, fila in enumerate(escalera.filas):
            movimientos.append(fila.animate.shift(UP * 0.30 * nivel))
        self.play(*movimientos, run_time=1.0)
        for nivel, fila in enumerate(escalera.filas):
            inicio = escalera.primera_posicion(nivel)
            rotulo = Text(
                f"capa {inicio}", font=FUENTE_MONO, color=COLORES_CAPA[nivel % 4], font_size=21
            )
            rotulo.next_to(fila, RIGHT, buff=0.3)
            rotulos_capa.add(rotulo)
        self.play(FadeIn(rotulos_capa, lag_ratio=0.25), run_time=0.9)
        self.wait(0.5)

        # 2) Que vale el coeficiente para una capa sola.
        red = Red(4, CASOS[0][2], CASOS[0][3]).move_to([3.4, -0.7, 0])
        self.play(FadeIn(red), run_time=0.8)
        self.play(FadeOut(rebanar), run_time=0.3)

        detalle = subtitulo(
            "Capa 3 = (0, 0, 1, 1): w1 y w2 salen gratis, w3 y w4 cuestan 1.", tam=26
        ).next_to(cabecera, DOWN, buff=0.3)
        self.play(FadeIn(detalle, shift=UP * 0.15), run_time=0.8)
        red.pintar_nivel(self, 2)
        costo, camino = mejor_camino(4, CASOS[0][2], 2)
        trazos = red.trazar(self, camino)
        numerador = Text(
            f"f = c[2] = {costo}", font=FUENTE_MONO, color=DESTACADO, font_size=26
        ).next_to(red, DOWN, buff=0.35)
        self.play(Write(numerador), run_time=0.7)
        self.wait(0.5)

        denominador = Text(
            "w1 + ... + wk  =  k - 3 + 1",
            font=FUENTE_MONO,
            color=ACENTO,
            font_size=26,
        ).next_to(numerador, DOWN, buff=0.3)
        cuantas = subtitulo(
            "(las posiciones de la capa que caen entre 1 y k)", tam=20
        ).next_to(denominador, DOWN, buff=0.26)
        self.play(FadeIn(denominador, shift=UP * 0.15), FadeIn(cuantas), run_time=0.7)
        self.wait(0.6)

        self.play(
            FadeOut(trazos),
            FadeOut(numerador),
            FadeOut(denominador),
            FadeOut(cuantas),
            FadeOut(detalle),
            run_time=0.5,
        )

        # 3) Que es mezclar capas, y por que alcanza con mirar las puras.
        dibujo = self.definir_mezcla(cabecera, escalera, rotulos_capa, red)
        titulo_sec, argumento = self.argumento_de_la_mezcla(cabecera, dibujo)
        self.dibujar_mediante(titulo_sec, argumento)
        self.play(FadeIn(cabecera), run_time=0.4)

        infimo = subtitulo(
            "La capa pura i > 1 tendría w1 = 0, que no vale; pero (1,...,1,T,...,T) se le acerca.",
            tam=26,
        ).next_to(cabecera, DOWN, buff=0.3)
        self.play(FadeIn(infimo, shift=UP * 0.15), run_time=0.9)
        self.wait(0.8)
        por_eso = subtitulo("Por eso es ínfimo y no mínimo.", tam=26).next_to(
            infimo, DOWN, buff=0.25
        )
        self.play(FadeIn(por_eso), run_time=0.6)
        self.wait(0.8)

        desvanecer_todo(self, tiempo=0.6)

        formula = Text(
            "ínfimo(k)  =  min  c[i] / (k - i)      con 0 <= i < k",
            font=FUENTE_MONO,
            color=DESTACADO,
            font_size=32,
        ).move_to([0, 0.25, 0])
        pie = subtitulo(
            "c[i] = mínimo de enlaces con índice >= i en un camino de 1 a N (BFS 0-1).",
            tam=25,
        ).next_to(formula, DOWN, buff=0.5)
        self.play(Write(formula), run_time=1.3)
        self.play(FadeIn(pie, shift=UP * 0.15), run_time=0.8)
        self.wait(1.2)

        desvanecer_todo(self)

    # ------------------------------------------------------------------ #

    def definir_mezcla(
        self, cabecera: Text, escalera: Escalera, rotulos: VGroup, red: Red
    ) -> VGroup:
        """Que es una capa "pura" y que es una "mezcla", dibujadas como escaleras."""
        self.play(FadeOut(escalera), FadeOut(rotulos), FadeOut(red), run_time=0.5)

        intro = linea_texto(
            "Toda escalera se arma con coeficientes ai >= 0:", tam=26
        ).next_to(cabecera, DOWN, buff=0.28)
        formula = linea_mono(
            "w  =  a1*capa1  +  a2*capa2  +  ...  +  aM*capaM", tam=25
        ).next_to(intro, DOWN, buff=0.26)
        self.play(FadeIn(intro, shift=UP * 0.15), run_time=0.55)
        self.play(FadeIn(formula, shift=UP * 0.15), run_time=0.6)

        mezcla = Escalera([1, 2, 2, 2]).scale(0.62)
        pura_1 = Escalera([1, 1, 1, 1]).scale(0.62)
        pura_2 = Escalera([0, 1, 1, 1], color_desde=1).scale(0.62)
        igual = Text("=", font=FUENTE_MONO, color=TENUE, font_size=34)
        mas = Text("+", font=FUENTE_MONO, color=TENUE, font_size=34)
        cuenta = VGroup(mezcla, igual, pura_1, mas, pura_2).arrange(
            RIGHT, buff=0.52, aligned_edge=DOWN
        )
        igual.shift(UP * 0.34)
        mas.shift(UP * 0.34)
        cuenta.move_to([0, -0.15, 0])

        rotulo_mezcla = VGroup(
            Text("mezcla", font=FUENTE_MONO, color=DESTACADO, font_size=22),
            Text("w = (1,2,2,2)", font=FUENTE_MONO, color=TINTA, font_size=19),
        ).arrange(DOWN, buff=0.10)
        rotulo_mezcla.next_to(mezcla, UP, buff=0.24)
        etiquetas = VGroup(rotulo_mezcla)
        for esc, nombre, coeficiente, color in (
            (pura_1, "capa 1", "a1 = 1", ACENTO),
            (pura_2, "capa 2", "a2 = 1", ACENTO_2),
        ):
            arriba = Text(nombre, font=FUENTE_MONO, color=color, font_size=22)
            arriba.next_to(esc, UP, buff=0.24)
            abajo = Text(coeficiente, font=FUENTE_MONO, color=color, font_size=20)
            abajo.next_to(esc, DOWN, buff=0.18)
            etiquetas.add(arriba, abajo)

        self.play(FadeIn(cuenta, shift=UP * 0.2, lag_ratio=0.15), run_time=1.0)
        self.play(FadeIn(etiquetas, lag_ratio=0.2), run_time=0.7)
        self.wait(0.9)

        definicion = VGroup(
            linea_texto("Apilar capas es sumar escaleras.", tam=25),
            linea_texto(
                'Un solo ai > 0 es una capa "pura"; dos o más a la vez, una "mezcla".',
                tam=25,
            ),
        ).arrange(DOWN, buff=0.22)
        definicion.move_to([0, -2.4, 0])
        self.play(FadeIn(definicion[0], shift=UP * 0.12), run_time=0.55)
        self.play(FadeIn(definicion[1], shift=UP * 0.12), run_time=0.6)
        self.wait(1.3)
        return VGroup(intro, formula, cuenta, etiquetas, definicion)

    def argumento_de_la_mezcla(
        self, cabecera: Text, previo: VGroup
    ) -> tuple[Text, VGroup]:
        """Las dos mitades: el numerador solo sube, el denominador es lineal."""
        titulo_sec = linea_texto("Mezclar capas nunca baja el cociente", tam=30)
        titulo_sec.set_color(TINTA).to_edge(UP, buff=0.7)
        self.play(FadeOut(previo), FadeOut(cabecera), run_time=0.45)
        self.play(FadeIn(titulo_sec, shift=DOWN * 0.12), run_time=0.55)

        nombres = linea_mono(
            "fi = f(capa i) = c[i-1]        Di = k - i + 1", tam=23, color=TENUE
        )
        paso_1 = linea_texto("1)  f es un mínimo de sumas: cóncava y homogénea.", tam=25)
        frm_1 = linea_mono(
            "f(a1*capa1 + a2*capa2)  >=  a1*f1 + a2*f2", tam=24, color=DESTACADO
        )
        nota_1 = linea_texto(
            "el mínimo de una suma nunca es menor que la suma de los mínimos", tam=21
        )
        paso_2 = linea_texto("2)  El denominador sí es exactamente lineal.", tam=25)
        frm_2 = linea_mono("w1 + ... + wk  =  a1*D1 + a2*D2", tam=24, color=ACENTO)
        frm_3 = linea_mono(
            "cociente  >=  (a1*f1 + a2*f2) / (a1*D1 + a2*D2)", tam=24, color=POSITIVO
        )
        nota_3 = linea_texto(
            "un promedio ponderado (una mediante) de los cocientes puros f1/D1 y f2/D2",
            tam=21,
        )

        cuerpo = VGroup(
            nombres, paso_1, frm_1, nota_1, paso_2, frm_2, frm_3, nota_3
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.26)
        for sangrado in (frm_1, nota_1, frm_2):
            sangrado.shift(RIGHT * 0.55)
        # La conclusion queda al margen y un poco mas abajo: no es parte del 2).
        for cierre_bloque in (frm_3, nota_3):
            cierre_bloque.shift(DOWN * 0.16)
        cuerpo.move_to([0, -0.2, 0])

        self.play(FadeIn(nombres), run_time=0.5)
        self.play(
            FadeIn(paso_1, shift=UP * 0.12), FadeIn(frm_1, shift=UP * 0.12), run_time=0.7
        )
        self.play(FadeIn(nota_1), run_time=0.45)
        self.wait(1.1)
        self.play(
            FadeIn(paso_2, shift=UP * 0.12), FadeIn(frm_2, shift=UP * 0.12), run_time=0.7
        )
        self.wait(1.0)
        self.play(FadeIn(frm_3, shift=UP * 0.12), FadeIn(nota_3), run_time=0.8)
        self.wait(1.3)

        matiz = linea_texto(
            "Las capas con i > k no tocan el denominador: sacarlas solo baja el "
            "numerador, así que sobran.",
            tam=20,
        ).move_to([0, -3.4, 0])
        self.play(FadeIn(matiz), run_time=0.5)
        self.wait(1.2)
        return titulo_sec, VGroup(cuerpo, matiz)

    def dibujar_mediante(self, titulo_sec: Text, previo: VGroup) -> None:
        """La mediante de dos cocientes cae entre los dos: nunca baja del menor."""
        self.play(FadeOut(previo), run_time=0.4)
        pura_2, mediante, pura_1 = 1.0 / 3.0, 3.0 / 7.0, 1.0 / 2.0

        intro = linea_texto(
            "Con la red del ejemplo y k = 4:   f1/D1 = 2/4   y   f2/D2 = 1/3.", tam=25
        ).next_to(titulo_sec, DOWN, buff=0.32)

        recta = RectaValores(0.28, 0.55, largo=10.0)
        zona = recta.agregar_zona(0.28, pura_2, NEGATIVO)
        tramo = recta.agregar_tramo(pura_2, pura_1, DESTACADO)
        marca_2 = recta.agregar_marca(pura_2, ACENTO_2, "0.333")
        marca_med = recta.agregar_marca(mediante, POSITIVO, "0.429")
        marca_1 = recta.agregar_marca(pura_1, ACENTO, "0.500")
        no_llega = cruz(NEGATIVO, tam=0.13, grosor=5)
        no_llega.move_to([(recta.x_de(0.28) + recta.x_de(pura_2)) / 2, 0.42, 0])
        aviso = Text(
            "ninguna mezcla llega acá",
            font=FUENTE_TEXTO,
            color=NEGATIVO,
            font_size=19,
        )
        aviso.move_to([recta.x_de(0.28) + 1.6, 0.95, 0])
        recta.add(no_llega, aviso)
        recta.move_to([0, -1.3, 0])

        columnas = VGroup()
        for valor, nombre, arriba, abajo, color in (
            (pura_2, "capa 2", "1", "3", ACENTO_2),
            (mediante, "mediante", "2 + 1", "4 + 3", POSITIVO),
            (pura_1, "capa 1", "2", "4", ACENTO),
        ):
            columna = VGroup(
                Text(nombre, font=FUENTE_MONO, color=color, font_size=21),
                fraccion(arriba, abajo, color=color, tam=26),
            ).arrange(DOWN, buff=0.18)
            columna.move_to([recta.x_de(valor), 1.2, 0])
            columnas.add(columna)

        self.play(FadeIn(intro, shift=UP * 0.12), run_time=0.6)
        self.play(FadeIn(columnas[0]), FadeIn(columnas[2]), run_time=0.7)
        self.wait(0.6)
        self.play(Create(recta.eje), run_time=0.5)
        self.play(FadeIn(marca_2), FadeIn(marca_1), run_time=0.6)
        self.wait(0.5)
        self.play(FadeIn(columnas[1], shift=UP * 0.15), run_time=0.7)
        self.play(FadeIn(tramo), FadeIn(marca_med), run_time=0.6)
        self.wait(1.0)
        self.play(FadeIn(zona), FadeIn(no_llega), FadeIn(aviso), run_time=0.6)
        self.wait(1.1)

        # Que en escena quede solo el grupo, para que el fundido final se lleve
        # todas las piezas de una vez.
        piezas = (recta.eje, zona, tramo, marca_2, marca_med, marca_1, no_llega, aviso)
        for pieza in piezas:
            self.remove(pieza)
        self.add(recta)

        cierre = VGroup(
            linea_texto(
                "La mediante nunca cae por debajo de la más chica, y el cociente es aún "
                "mayor.",
                tam=24,
            ),
            linea_texto(
                "Así que el mínimo está siempre en una capa pura: alcanza mirar M casos.",
                tam=24,
            ),
        ).arrange(DOWN, buff=0.22)
        cierre.move_to([0, -3.05, 0])
        self.play(FadeIn(cierre[0], shift=UP * 0.12), run_time=0.6)
        self.play(FadeIn(cierre[1], shift=UP * 0.12), run_time=0.6)
        self.wait(1.4)
        self.play(
            FadeOut(intro),
            FadeOut(columnas),
            FadeOut(recta),
            FadeOut(cierre),
            FadeOut(titulo_sec),
            run_time=0.5,
        )

    # ------------------------------------------------------------------ #

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.2, tam_fuente=15)
        if self.panel.height > 7.3:
            self.panel.scale_to_fit_height(7.3)
        self.panel.to_edge(LEFT, buff=0.35)
        self.panel.aparecer(self)

        self.leyenda = Text(
            "verde: gratis    ·    rojo: cuesta 1",
            font=FUENTE_TEXTO,
            color=TENUE,
            font_size=19,
        ).move_to([4.3, 3.5, 0])
        self.play(FadeIn(self.leyenda), run_time=0.5)

        self.vars = PanelVariables(["lev", "c", "k", "inf"], tam=22)
        self.vars.move_to([0.2, 1.9, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.7)

        self.salida = PanelSalida(ancho=6.4, alto=3.0)
        self.salida.move_to([2.6, -2.4, 0])
        self.play(
            Create(self.salida.marco),
            Write(self.salida.rotulo_in),
            Write(self.salida.rotulo_out),
            FadeIn(self.salida.nota),
            run_time=0.9,
        )
        self.red: Red | None = None
        self.wait(0.2)

    # ------------------------------------------------------------------ #

    def correr_caso(
        self,
        archivo: str,
        n: int,
        aristas: list[tuple[int, int]],
        posiciones: list[tuple[float, float]],
        esperado: list[float],
    ) -> None:
        m = len(aristas)
        rotulo = subtitulo(f"caso {archivo}", tam=24).move_to([0.2, 3.5, 0])
        self.play(FadeIn(rotulo, shift=DOWN * 0.15), run_time=0.5)

        for nombre in ("lev", "c", "k", "inf"):
            self.vars.asignar(self, nombre, "-", color=TENUE, tiempo=0.12)

        self.salida.limpiar(self)
        enlaces = " ".join(f"{a}-{b}" for a, b in aristas)
        self.salida.escribir_entrada(self, f"{n} {m} | {enlaces}")

        nueva_red = Red(n, aristas, posiciones).move_to([4.3, 1.95, 0])
        if self.red is None:
            self.play(FadeIn(nueva_red), run_time=0.7)
        else:
            self.play(FadeOut(self.red), FadeIn(nueva_red), run_time=0.7)
        self.red = nueva_red

        costos = self.recorrer_niveles(n, aristas)
        self.recorrer_k(costos, esperado, archivo)

        self.play(FadeOut(rotulo), run_time=0.4)

    def recorrer_niveles(self, n: int, aristas: list[tuple[int, int]]) -> list[int]:
        """Una BFS 0-1 por cada nivel: cuantos enlaces caros usa el mejor camino."""
        self.panel.ir_a(self, L_COSTOS, tiempo=0.5)
        costos: list[int] = []
        for nivel in range(len(aristas)):
            self.vars.asignar(self, "lev", nivel, color=ACENTO, tiempo=0.3)
            self.panel.ir_a(self, L_DEF, tiempo=0.25)
            self.red.pintar_nivel(self, nivel, tiempo=0.45)
            self.panel.ir_a(self, L_WHILE, tiempo=0.2)
            self.panel.ir_a(self, L_DD, tiempo=0.2)
            self.panel.ir_a(self, L_CARA, tiempo=0.2)

            costo, camino = mejor_camino(n, aristas, nivel)
            trazos = self.red.trazar(self, camino, tiempo=0.55)
            self.panel.ir_a(self, L_RETURN, tiempo=0.25)
            costos.append(costo)
            self.vars.asignar(self, "c", str(costos), color=DESTACADO, tiempo=0.35)
            self.wait(0.25)
            self.play(FadeOut(trazos), run_time=0.3)
        return costos

    def recorrer_k(
        self, costos: list[int], esperado: list[float], archivo: str
    ) -> None:
        """Para cada k, el mejor de los cocientes c[i] / (k - i)."""
        self.panel.ir_a(self, L_FOR_K, tiempo=0.4)
        for k in range(1, len(costos) + 1):
            self.vars.asignar(self, "k", k, color=ACENTO, tiempo=0.3)
            self.panel.ir_a(self, L_MIN, tiempo=0.3)

            candidatos, valores = self.fila_candidatos(costos, k)
            self.play(FadeIn(candidatos, shift=UP * 0.15, lag_ratio=0.2), run_time=0.6)
            mejor = min(range(k), key=lambda i: valores[i])
            self.play(
                candidatos[mejor][1].animate.set_color(DESTACADO),
                Circumscribe(candidatos[mejor], color=DESTACADO),
                run_time=0.7,
            )

            valor = valores[mejor]
            assert abs(valor - esperado[k - 1]) < 1e-9, (
                f"{archivo}: para k={k} se esperaba {esperado[k - 1]}, salio {valor}"
            )
            self.vars.asignar(self, "inf", f"{valor:.4f}", color=DESTACADO, tiempo=0.35)
            self.panel.ir_a(self, L_PRINT, tiempo=0.3)
            self.salida.agregar_linea(self, f"k={k}   {valor:.4f}", tiempo=0.45)
            self.play(FadeOut(candidatos), run_time=0.3)

        tilde = tilde_ok().next_to(self.salida.marco, RIGHT, buff=0.25)
        self.play(FadeIn(tilde, scale=1.5), Flash(tilde, color=POSITIVO), run_time=0.7)
        self.wait(0.9)
        self.play(FadeOut(tilde), run_time=0.3)

    def fila_candidatos(self, costos: list[int], k: int) -> tuple[VGroup, list[float]]:
        items = VGroup()
        valores: list[float] = []
        for i in range(k):
            valor = costos[i] / (k - i)
            valores.append(valor)
            expresion = Text(
                f"c[{i}]/{k - i}", font=FUENTE_MONO, color=TENUE, font_size=18
            )
            numero = Text(
                f"{valor:.4f}", font=FUENTE_MONO, color=TINTA, font_size=23
            )
            items.add(VGroup(expresion, numero).arrange(DOWN, buff=0.12))
        items.arrange(RIGHT, buff=0.5)
        if items.width > 6.6:
            items.scale_to_fit_width(6.6)
        items.move_to([2.6, 0.2, 0])
        return items, valores

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("Flujo de mensajes", tam=40),
            subtitulo(
                "Rebanada en capas, la escalera de demoras deja M problemas de camino mínimo.",
                tam=27,
            ),
            subtitulo("Y el ínfimo es siempre el mejor de esos cocientes.", tam=26),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.3)
        self.play(FadeIn(cierre[2]), run_time=0.7)
        self.wait(1.3)
        self.play(FadeOut(cierre), run_time=0.8)
