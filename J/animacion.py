"""Animacion del Problema J - "Jugando TAPum" (TAP 2026).

Render:
    uv run manim render -qh J/animacion.py ProblemaJ
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from manim import (  # noqa: E402
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    AnimationGroup,
    ArcBetweenPoints,
    Create,
    FadeIn,
    FadeOut,
    Flash,
    Line,
    Rectangle,
    ReplacementTransform,
    Scene,
    SurroundingRectangle,
    Text,
    VGroup,
    Write,
)

from comun.estilo import (  # noqa: E402
    ACENTO,
    ACENTO_2,
    DESTACADO,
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
    Terminal,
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

# Un color por caracter: asi "tres distintos dos a dos" se ve como
# "tres colores distintos", sin tener que leer las letras.
COLOR_LETRA = {"T": ACENTO, "A": ACENTO_2, "P": DESTACADO}

CODIGO = """def resolver(s):
    n = len(s)
    dif = distintos(s)     # dif[i]: los j con s[j]!=s[i]
    dp  = [1 << i for i in range(n + 1)]   # filas
    dpT = [(1 << i) >> 1 for i in range(n + 1)]
    for largo in range(3, n + 1, 3):
        for L in range(n - largo + 1):
            R = L + largo
            cand = dp[L + 1] & dif[L] & ((1 << R) - 1)
            while cand:
                bajo = cand & -cand
                i = bajo.bit_length() - 1
                cand ^= bajo
                js = dif[L] & dif[i] & dp[i+1] & dpT[R]
                if js:
                    dp[L] |= 1 << R
                    dpT[R] |= (1 << L) >> 1
                    break
    return "S" if dp[0] >> n & 1 else "N\""""

# Indices (0-based) de las lineas del panel de codigo.
L_DIF = 2
L_DP = 3
L_LARGO = 5
L_L = 6
L_R = 7
L_CAND = 8
L_WHILE = 9
L_I = 11
L_JS = 13
L_IF = 14
L_SET = 15
L_BREAK = 17
L_RET = 18

CASOS = [
    ("J1.in", "AAPTTAPPT", "S"),
    ("J2.in", "AAAPPPTTT", "N"),
]

# Las jugadas del ejemplo del enunciado: AAPTTAPPT -> AAPTPT -> APT -> vacia.
JUGADAS_DEMO = [4, 1, 0]

# ------------------------------------------------------------------------- #
# Datos del capitulo del bitset.
#
# Todo esto es el estado real de `solucion.py` sobre AAPTTAPPT (n = 9) en el
# momento de evaluar el rango [0, 9) con i = 7: las cuatro mascaras se cruzan
# y sobrevive un unico candidato, j = 8, que es justo el testigo que ya conto
# la escena de la idea (la ficha 0 se va con la 7 y la 8).
# ------------------------------------------------------------------------- #

CADENA_BITS = "AAPTTAPPT"
BITSET_L, BITSET_I, BITSET_R = 0, 7, 9

MASCARAS_DEMO = [
    ("dif[L]", "distintos de s[L]", [2, 3, 4, 6, 7, 8]),
    ("dif[i]", "distintos de s[i]", [0, 1, 3, 4, 5, 8]),
    ("dp[i+1]", "cierran [i+1, j)", [8]),
    ("dpT[R]", "cierran [j+1, R)", [8]),
]


def etapas_interseccion(n: int) -> list[list[int]]:
    """Los candidatos que van quedando al cruzar las mascaras de a una."""
    quedan = list(range(n))
    etapas = []
    for _, _, bits in MASCARAS_DEMO:
        prendidos = set(bits)
        quedan = [k for k in quedan if k in prendidos]
        etapas.append(list(quedan))
    return etapas


ENUNCIADO = [
    (
        None,
        "A Juana le regalaron uno de los mas divertidos juegos de ingenio jamas "
        "creados: ¡el TAPum!",
    ),
    (
        None,
        "El juego de TAPum comienza con una cadena formada por N caracteres. Esta "
        "cadena tiene la misma cantidad de caracteres ‘T’, ‘A’ y ‘P’, que son los "
        "unicos que aparecen.",
    ),
    (
        None,
        "En una jugada, se pueden elegir tres caracteres consecutivos de la cadena y "
        "distintos dos a dos, y hacerlos... ¡TAPum! Hacerlos TAPum significa eliminar "
        "de la cadena estos tres caracteres consecutivos y distintos entre si. Al "
        "eliminar caracteres de la cadena, los restantes mantienen su orden relativo.",
    ),
    (
        None,
        "Se gana el juego de TAPum si tras cero o mas jugadas, se logra hacer ¡TAPum! "
        "de todos los N caracteres de la cadena, de manera tal que no quede ninguno. "
        "Decidir si es posible ganar el juego o no.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "Una linea con una cadena de N caracteres (3 <= N <= 999). Todos los "
        "caracteres de la cadena son ‘T’, ‘A’ o ‘P’ y cada uno de ellos aparece la "
        "misma cantidad de veces.",
    ),
    (
        "Salida",
        "Una linea con el caracter ‘S’ para indicar que si es posible ganar el juego, "
        "o ‘N’ para indicar que no es posible.",
    ),
]

EJEMPLOS_ENUNCIADO = [("AAPTTAPPT", "S"), ("AAAPPPTTT", "N")]


def analizar(s: str) -> tuple[dict[tuple[int, int], bool], dict[tuple[int, int], tuple[int, int]]]:
    """El mismo DP que `solucion.py`, pero guardando el testigo (i, j) de cada celda."""
    n = len(s)
    vacia = [[False] * (n + 1) for _ in range(n + 1)]
    for k in range(n + 1):
        vacia[k][k] = True

    ok: dict[tuple[int, int], bool] = {}
    testigo: dict[tuple[int, int], tuple[int, int]] = {}
    for largo in range(3, n + 1, 3):
        for L in range(n - largo + 1):
            R = L + largo
            hallado: tuple[int, int] | None = None
            for i in range(L + 1, R, 3):
                if not vacia[L + 1][i] or s[i] == s[L]:
                    continue
                for j in range(i + 1, R):
                    if s[j] == s[L] or s[j] == s[i]:
                        continue
                    if vacia[i + 1][j] and vacia[j + 1][R]:
                        hallado = (i, j)
                        break
                if hallado:
                    break
            ok[(L, largo)] = hallado is not None
            if hallado:
                vacia[L][R] = True
                testigo[(L, largo)] = hallado
    return ok, testigo


def ficha(c: str, lado: float = 0.62) -> VGroup:
    """Una fichita con un caracter, pintada segun la letra."""
    color = COLOR_LETRA[c]
    caja = Rectangle(
        width=lado,
        height=lado,
        stroke_color=color,
        stroke_width=2.5,
        fill_color=color,
        fill_opacity=0.16,
    )
    caja.round_corners(0.1)
    letra = Text(c, font=FUENTE_MONO, weight="BOLD", color=color, font_size=int(lado * 44))
    letra.move_to(caja)
    return VGroup(caja, letra)


class FilaBits(VGroup):
    """Un bitset dibujado: una celda por posicion, prendida si el bit esta en 1."""

    def __init__(
        self,
        bits,
        n: int,
        lado: float = 0.36,
        paso: float | None = None,
        color=ACENTO,
        con_indices: bool = False,
    ):
        super().__init__()
        self.lado = lado
        self.paso = lado + 0.08 if paso is None else paso
        self.color = color
        self.bits: set[int] = set()

        self.celdas = VGroup()
        for k in range(n):
            celda = Rectangle(width=lado, height=lado, stroke_width=1.4)
            celda.round_corners(0.05)
            celda.move_to([self._x(k, n), 0, 0])
            self.celdas.add(celda)
        self.add(self.celdas)

        if con_indices:
            self.indices = VGroup()
            for k in range(n):
                rot = Text(str(k), font=FUENTE_MONO, color=TENUE, font_size=15)
                rot.move_to([self._x(k, n), -lado / 2 - 0.22, 0])
                self.indices.add(rot)
            self.add(self.indices)

        self.poner(bits)

    def _x(self, k: int, n: int) -> float:
        return (k - (n - 1) / 2) * self.paso

    def _pintar(self, celda: Rectangle, prendido: bool) -> None:
        if prendido:
            celda.set_stroke(self.color, width=1.8, opacity=1.0)
            celda.set_fill(self.color, opacity=0.72)
        else:
            celda.set_stroke(TENUE, width=1.2, opacity=0.5)
            celda.set_fill(TENUE, opacity=0.05)

    def poner(self, bits) -> None:
        """Fija los bits de una, sin animar."""
        self.bits = set(bits)
        for k, celda in enumerate(self.celdas):
            self._pintar(celda, k in self.bits)

    def animar_a(self, bits) -> list:
        """Animaciones para pasar a `bits`; solo toca las celdas que cambian."""
        nuevos = set(bits)
        anims = []
        for k, celda in enumerate(self.celdas):
            if (k in nuevos) == (k in self.bits):
                continue
            if k in nuevos:
                anims.append(
                    celda.animate.set_fill(self.color, opacity=0.72).set_stroke(
                        self.color, width=1.8, opacity=1.0
                    )
                )
            else:
                anims.append(
                    celda.animate.set_fill(TENUE, opacity=0.05).set_stroke(
                        TENUE, width=1.2, opacity=0.5
                    )
                )
        self.bits = nuevos
        return anims


class Cinta(VGroup):
    """Fila de fichas que se puede acortar sacando tres de ellas."""

    def __init__(self, s: str, lado: float = 0.62, sep: float = 0.12):
        super().__init__()
        self.lado = lado
        self.paso = lado + sep
        self.fichas = VGroup(*[ficha(c, lado) for c in s])
        self.add(self.fichas)
        self.acomodar()

    def acomodar(self) -> None:
        n = len(self.fichas)
        for k, f in enumerate(self.fichas):
            f.move_to([(k - (n - 1) / 2) * self.paso, 0, 0])

    def ventana(self, k: int, cuantas: int = 3) -> Rectangle:
        marco = Rectangle(
            width=cuantas * self.paso + 0.1,
            height=self.lado + 0.28,
            stroke_color=DESTACADO,
            stroke_width=4,
        )
        marco.round_corners(0.12)
        centro = VGroup(*self.fichas[k : k + cuantas]).get_center()
        return marco.move_to([centro[0], self.fichas[0].get_center()[1], 0])

    def jugar(self, escena: Scene, k: int, tiempo: float = 1.0) -> None:
        """Hace TAPum con las tres fichas que arrancan en `k`."""
        marco = self.ventana(k)
        escena.play(Create(marco), run_time=0.5)
        salen = VGroup(*self.fichas[k : k + 3])
        escena.play(Flash(salen, color=DESTACADO, line_length=0.3), run_time=0.5)
        escena.play(
            FadeOut(salen, scale=1.6),
            FadeOut(marco, scale=1.6),
            run_time=0.5,
        )
        for f in list(self.fichas[k : k + 3]):
            self.fichas.remove(f)
        if len(self.fichas) == 0:
            return
        destinos = []
        n = len(self.fichas)
        for idx, f in enumerate(self.fichas):
            destinos.append(f.animate.move_to([(idx - (n - 1) / 2) * self.paso, 0, 0]))
        escena.play(*destinos, run_time=tiempo * 0.6)


class Piramide(VGroup):
    """La cinta de fichas y, debajo, un triangulo de celdas: una por intervalo.

    La celda de la fila `largo` en la columna `L` cubre el intervalo [L, L+largo)
    y se enciende cuando ese pedazo se puede vaciar entero.
    """

    def __init__(self, s: str, lado: float = 0.5, sep: float = 0.09, alto_fila: float = 0.55):
        super().__init__()
        self.s = s
        self.n = n = len(s)
        self.paso = lado + sep
        self.lado_celda = lado * 0.78

        self.fichas = VGroup(*[ficha(c, lado) for c in s])
        for k, f in enumerate(self.fichas):
            f.move_to([self.x_de(k), 0, 0])
        self.add(self.fichas)

        self.celdas: dict[tuple[int, int], Rectangle] = {}
        self.filas: dict[int, VGroup] = {}
        for idx, largo in enumerate(range(3, n + 1, 3)):
            fila = VGroup()
            y = -lado / 2 - 0.62 - alto_fila * idx
            for L in range(n - largo + 1):
                celda = Rectangle(
                    width=self.lado_celda,
                    height=self.lado_celda,
                    stroke_color=TENUE,
                    stroke_width=1.6,
                    fill_color=TENUE,
                    fill_opacity=0.06,
                )
                celda.round_corners(0.07)
                celda.move_to([(self.x_de(L) + self.x_de(L + largo - 1)) / 2, y, 0])
                self.celdas[(L, largo)] = celda
                fila.add(celda)
            rotulo = Text(str(largo), font=FUENTE_MONO, color=TENUE, font_size=17)
            rotulo.move_to([self.x_de(0) - self.paso * 1.15, y, 0])
            fila.add(rotulo)
            self.filas[largo] = fila
            self.add(fila)

    def x_de(self, k: int) -> float:
        """x de la ficha `k` *en el momento de construir* (coordenadas locales)."""
        return (k - (self.n - 1) / 2) * self.paso

    def xc(self, k: int) -> float:
        """x de la ficha `k` ahora, ya movido el grupo a su lugar en pantalla."""
        return self.fichas[k].get_center()[0]

    def y_fichas(self) -> float:
        return self.fichas[0].get_center()[1]

    def marco_ventana(self, L: int, largo: int) -> Rectangle:
        marco = Rectangle(
            width=largo * self.paso + 0.06,
            height=self.fichas[0].height + 0.22,
            stroke_color=DESTACADO,
            stroke_width=3.5,
        )
        marco.round_corners(0.1)
        x = (self.xc(L) + self.xc(L + largo - 1)) / 2
        return marco.move_to([x, self.y_fichas(), 0])

    def encender(self, celda: Rectangle, ok: bool):
        color = POSITIVO if ok else NEGATIVO
        return celda.animate.set_fill(color, opacity=0.6 if ok else 0.12).set_stroke(
            color, width=2.2 if ok else 1.6
        )

    def arco(self, a: int, b: int, arriba: bool = True):
        y = self.y_fichas()
        borde = self.fichas[0].height / 2 + 0.04
        signo = 1 if arriba else -1
        inicio = [self.xc(a), y + signo * borde, 0]
        fin = [self.xc(b), y + signo * borde, 0]
        arco = ArcBetweenPoints(inicio, fin, angle=-signo * 1.15)
        return arco.set_stroke(DESTACADO, width=3.5)

    def corchete(self, L: int, R: int):
        """Llave debajo de las fichas [L, R), el hueco que se vacia solo."""
        y = self.y_fichas() - self.fichas[0].height / 2 - 0.28
        if R <= L:
            return VGroup()
        izq = self.xc(L) - self.paso * 0.42
        der = self.xc(R - 1) + self.paso * 0.42
        base = Line([izq, y, 0], [der, y, 0])
        pata_i = Line([izq, y, 0], [izq, y + 0.12, 0])
        pata_d = Line([der, y, 0], [der, y + 0.12, 0])
        return VGroup(base, pata_i, pata_d).set_stroke(ACENTO_2, width=3)


class ProblemaJ(Scene):
    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.explicar_bitset()
        self.armar_tablero()
        for archivo, cadena, esperado in CASOS:
            self.correr_caso(archivo, cadena, esperado)
        self.cerrar()

    # ------------------------------------------------------------------ #

    def presentar(self) -> None:
        placa = portada(
            "J",
            "Jugando TAPum",
            "el primero elige dos socios y parte el resto en tres",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=0.9)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema J - Jugando TAPum", ENUNCIADO)
        relato.mostrar(self)

        # Sin recortar cada parte por separado: se compone entera y despues se
        # escala una sola vez, para que toda la tipografia quede consistente.
        formato = PaginaEnunciado(
            "Entrada y salida", ENTRADA_SALIDA, alto_max=99, con_pista=False
        )
        tabla = TablaEjemplos(EJEMPLOS_ENUNCIADO)
        rotulo_ej = Text(
            "Ejemplos", font=FUENTE_TEXTO, weight="BOLD", color=ACENTO_2, font_size=24
        )
        ejemplos = VGroup(rotulo_ej, tabla).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        pagina = VGroup(formato, ejemplos, formato.pista).arrange(
            DOWN, aligned_edge=LEFT, buff=0.6
        )
        if pagina.height > 6.6:
            pagina.scale_to_fit_height(6.6)
        pagina.move_to(ORIGIN)

        self.play(FadeIn(pagina, shift=UP * 0.2), run_time=0.9)
        self.wait(tiempo_de_lectura(formato.texto_plano) + 0.4)
        self.play(FadeOut(pagina), run_time=0.6)

    # ------------------------------------------------------------------ #

    def explicar_idea(self) -> None:
        self.idea_jugar()
        self.idea_atascarse()
        self.idea_socios()

    def idea_jugar(self) -> None:
        cabecera = subtitulo(
            "Una jugada: tres fichas pegadas y de tres colores distintos, ¡TAPum!",
            tam=28,
        ).to_edge(UP, buff=1.0)
        self.play(Write(cabecera), run_time=1.2)

        cinta = Cinta("AAPTTAPPT").move_to(ORIGIN + UP * 0.2)
        self.play(FadeIn(cinta.fichas, shift=UP * 0.2, lag_ratio=0.08), run_time=1.0)
        self.wait(0.4)

        for k in JUGADAS_DEMO:
            cinta.jugar(self, k)
            self.wait(0.15)

        vacia = Text(
            "cadena vacía: ¡ganó!", font=FUENTE_TEXTO, color=POSITIVO, font_size=34
        ).move_to(cinta)
        self.play(FadeIn(vacia, scale=1.3), run_time=0.7)
        self.wait(0.7)
        self.play(FadeOut(cabecera), FadeOut(vacia), FadeOut(cinta), run_time=0.6)

    def idea_atascarse(self) -> None:
        cabecera = subtitulo(
            "Pero a veces no hay ni una sola jugada posible.", tam=28
        ).to_edge(UP, buff=1.0)
        self.play(Write(cabecera), run_time=1.0)

        cinta = Cinta("AAAPPPTTT").move_to(ORIGIN + UP * 0.3)
        self.play(FadeIn(cinta.fichas, shift=UP * 0.2, lag_ratio=0.08), run_time=0.9)

        marco = cinta.ventana(0)
        equis = cruz(tam=0.16).next_to(marco, DOWN, buff=0.45)
        self.play(Create(marco), FadeIn(equis), run_time=0.6)
        for k in range(1, 7):
            destino = cinta.ventana(k)
            self.play(
                marco.animate.move_to(destino),
                equis.animate.move_to(
                    [destino.get_center()[0], equis.get_center()[1], 0]
                ),
                run_time=0.32,
            )
        self.wait(0.4)

        veredicto = subtitulo(
            "Ninguna ventana tiene los tres colores: perdió antes de empezar.", tam=26
        ).next_to(cinta, DOWN, buff=1.35)
        self.play(FadeIn(veredicto, shift=UP * 0.2), run_time=0.8)
        self.wait(0.9)
        desvanecer_todo(self, tiempo=0.6)

    def idea_socios(self) -> None:
        cabecera = subtitulo(
            "¿Cómo decidirlo sin probar todos los órdenes de jugada?", tam=28
        ).to_edge(UP, buff=0.85)
        self.play(Write(cabecera), run_time=1.1)

        pir = Piramide("AAPTTAPPT", lado=0.66, sep=0.14)
        pir.remove(*pir.filas.values())
        pir.move_to(ORIGIN + UP * 0.85)
        self.play(FadeIn(pir.fichas, shift=UP * 0.2, lag_ratio=0.06), run_time=0.9)

        clave = subtitulo(
            "La primera ficha también se tiene que ir alguna vez, con dos socios.",
            tam=26,
        ).next_to(pir, DOWN, buff=1.55)
        self.play(FadeIn(clave, shift=UP * 0.2), run_time=0.8)

        # El testigo real de AAPTTAPPT: la ficha 0 se va con la 7 y la 8.
        arco_a = pir.arco(0, 7)
        arco_b = pir.arco(7, 8)
        socios = VGroup(*[pir.fichas[k] for k in (0, 7, 8)])
        self.play(Create(arco_a), Create(arco_b), run_time=0.9)
        self.play(Flash(socios, color=DESTACADO, line_length=0.25), run_time=0.6)
        self.wait(0.6)

        hueco = pir.corchete(1, 7)
        rotulo_hueco = Text(
            "se vacía solo", font=FUENTE_TEXTO, color=ACENTO_2, font_size=22
        ).next_to(hueco, DOWN, buff=0.12)
        self.play(Create(hueco), FadeIn(rotulo_hueco), run_time=0.8)
        self.wait(0.6)

        moraleja = VGroup(
            subtitulo("Un rango [L, R) se vacía si su primera ficha", tam=26),
            subtitulo("encuentra socios i < j y los tres huecos", tam=26),
            subtitulo("se vacían cada uno por su cuenta.", tam=26),
        ).arrange(DOWN, buff=0.18)
        moraleja.next_to(clave, DOWN, buff=0.3)
        self.play(FadeOut(clave), FadeIn(moraleja, shift=UP * 0.2), run_time=0.8)
        self.wait(0.9)

        cierre = subtitulo(
            "Programación dinámica sobre intervalos, y solo los de largo múltiplo de 3.",
            tam=26,
        ).move_to(moraleja)
        self.play(FadeOut(moraleja), FadeIn(cierre, shift=UP * 0.2), run_time=0.8)
        self.wait(0.9)
        desvanecer_todo(self, tiempo=0.7)

    # ------------------------------------------------------------------ #
    # El bitset: por que hace falta y como se simula con enteros de Python.
    # ------------------------------------------------------------------ #

    def explicar_bitset(self) -> None:
        self.bitset_por_que()
        self.bitset_entero_es_conjunto()
        self.bitset_cuatro_mascaras()

    @staticmethod
    def _tabla_costo(filas, tam: float = 26, buff: float = 0.3) -> VGroup:
        """Dos columnas: el costo en mono a la izquierda, el motivo a la derecha."""
        costos = VGroup(
            *[Text(a, font=FUENTE_MONO, color=DESTACADO, font_size=tam) for a, _ in filas]
        )
        costos.arrange(DOWN, aligned_edge=RIGHT, buff=buff)
        motivos = VGroup()
        for (_, b), costo in zip(filas, costos):
            txt = Text(b, font=FUENTE_TEXTO, color=TENUE, font_size=tam)
            txt.next_to(costos, RIGHT, buff=0.42)
            txt.set_y(costo.get_center()[1])
            motivos.add(txt)
        return VGroup(costos, motivos)

    def bitset_por_que(self) -> None:
        cabecera = subtitulo(
            "El DP cierra. Pero contemos qué cuesta llenarlo a mano.", tam=28
        ).to_edge(UP, buff=0.85)
        self.play(Write(cabecera), run_time=1.0)

        cuenta = self._tabla_costo(
            [
                ("O(N^2)", "intervalos [L, R)"),
                ("x O(N)", "candidatos i"),
                ("x O(N)", "candidatos j"),
            ]
        )
        cuenta.move_to([-0.35, 1.75, 0])
        for k in range(3):
            self.play(
                FadeIn(cuenta[0][k], shift=RIGHT * 0.2),
                FadeIn(cuenta[1][k]),
                run_time=0.55 if k == 0 else 0.45,
            )

        x_der = cuenta[0][2].get_right()[0]
        regla = Line([-2.35, 0.68, 0], [1.65, 0.68, 0]).set_stroke(TENUE, width=2)
        total = Text("O(N^4)", font=FUENTE_MONO, weight="BOLD", color=NEGATIVO, font_size=44)
        total.move_to([-0.35, 0.18, 0])
        self.play(Create(regla), run_time=0.4)
        self.play(FadeIn(total, scale=1.25), run_time=0.6)
        pena = subtitulo("Con N de casi mil, eso es un billón de pasos.", tam=25)
        pena.move_to([0, -0.6, 0])
        self.play(FadeIn(pena, shift=UP * 0.15), run_time=0.6)
        self.wait(0.8)

        # El lazo de j es el que se va: pasa a ser una sola interseccion.
        fila_j = VGroup(cuenta[0][2], cuenta[1][2])
        tachon = Line(
            fila_j.get_left() + LEFT * 0.1, fila_j.get_right() + RIGHT * 0.1
        ).set_stroke(NEGATIVO, width=4)
        self.play(Create(tachon), run_time=0.45)

        nueva = self._tabla_costo([("x O(N/64)", "palabras de 64 bits")])
        nueva.shift(
            [
                x_der - nueva[0][0].get_right()[0],
                0.55 - nueva[0][0].get_center()[1],
                0,
            ]
        )
        arreglo = subtitulo(
            "Los j de un i fijo salen de una sola intersección de conjuntos.", tam=25
        )
        arreglo.move_to([0, -1.95, 0])
        self.play(
            FadeIn(nueva, shift=UP * 0.15),
            FadeOut(regla),
            FadeOut(total),
            FadeOut(pena),
            run_time=0.6,
        )
        self.play(FadeIn(arreglo, shift=UP * 0.15), run_time=0.6)
        self.wait(0.6)

        regla_2 = Line([-2.35, -0.15, 0], [1.65, -0.15, 0]).set_stroke(TENUE, width=2)
        nuevo_total = Text(
            "O(N^4 / 64)", font=FUENTE_MONO, weight="BOLD", color=DESTACADO, font_size=44
        )
        nuevo_total.move_to([-0.35, -0.68, 0])
        self.play(Create(regla_2), run_time=0.4)
        self.play(FadeIn(nuevo_total, scale=1.2), run_time=0.6)
        self.play(Flash(nuevo_total, color=DESTACADO, line_length=0.3), run_time=0.5)

        remate = subtitulo(
            "Y el break corta en el primer testigo: en la práctica, mucho menos.", tam=24
        )
        remate.move_to(arreglo)
        self.play(ReplacementTransform(arreglo, remate), run_time=0.6)
        self.wait(0.9)
        desvanecer_todo(self, tiempo=0.6)

    def bitset_entero_es_conjunto(self) -> None:
        cabecera = subtitulo(
            "Python no tiene bitset, pero sus enteros son de precisión arbitraria.",
            tam=27,
        ).to_edge(UP, buff=0.8)
        self.play(Write(cabecera), run_time=0.9)

        idea = subtitulo(
            "Un entero es un conjunto de posiciones: el bit k dice si k está.", tam=25
        )
        idea.next_to(cabecera, DOWN, buff=0.4)
        self.play(FadeIn(idea, shift=UP * 0.15), run_time=0.7)

        paso = 0.61
        fichas = VGroup(*[ficha(c, 0.52) for c in CADENA_BITS])
        for k, f in enumerate(fichas):
            f.move_to([(k - (len(CADENA_BITS) - 1) / 2) * paso, 1.5, 0])
        self.play(FadeIn(fichas, shift=DOWN * 0.15, lag_ratio=0.06), run_time=0.8)

        fila = FilaBits(
            MASCARAS_DEMO[0][2], len(CADENA_BITS), lado=0.42, paso=paso, con_indices=True
        )
        fila.move_to([0, 0.75, 0])
        rotulo = Text("dif[L] =", font=FUENTE_MONO, color=TINTA, font_size=22)
        rotulo.next_to(fila.celdas, LEFT, buff=0.35)
        self.play(FadeIn(fila, shift=UP * 0.15), FadeIn(rotulo), run_time=0.8)

        pie = subtitulo("prendidos exactamente los que no son 'A', el primer carácter.", tam=24)
        pie.move_to([0, -0.35, 0])
        self.play(FadeIn(pie, shift=UP * 0.15), run_time=0.7)
        self.wait(0.7)

        legenda = self._tabla_costo(
            [
                ("a & b", "intersección"),
                ("a | b", "unión"),
                ("a << k", "correr k lugares"),
            ],
            tam=24,
            buff=0.24,
        )
        legenda.move_to([-0.7, -1.5, 0])
        self.play(FadeIn(legenda, shift=UP * 0.15, lag_ratio=0.15), run_time=0.9)

        remate = subtitulo(
            "Cada operación toca todos los bits de una vez, como el bitset<N> de C++.",
            tam=24,
        )
        remate.next_to(legenda, DOWN, buff=0.5).set_x(0)
        self.play(FadeIn(remate, shift=UP * 0.15), run_time=0.7)
        self.wait(1.0)
        desvanecer_todo(self, tiempo=0.6)

    def bitset_cuatro_mascaras(self) -> None:
        n = len(CADENA_BITS)
        cabecera = subtitulo(
            f"Rango [{BITSET_L}, {BITSET_R}) con i = {BITSET_I}: "
            "¿qué j sirve de tercer socio?",
            tam=27,
        ).to_edge(UP, buff=0.75)
        self.play(Write(cabecera), run_time=0.9)

        paso, lado = 0.46, 0.38
        x_bits, x_rot, x_sig = 0.55, -1.85, 2.95
        filas: list[FilaBits] = []
        rotulos = VGroup()
        significados = VGroup()
        for idx, (nombre, sentido, bits) in enumerate(MASCARAS_DEMO):
            y = 1.95 - 0.62 * idx
            fila = FilaBits(bits, n, lado=lado, paso=paso).move_to([x_bits, y, 0])
            rot = Text(nombre, font=FUENTE_MONO, color=TINTA, font_size=21)
            rot.move_to([x_rot, y, 0], aligned_edge=RIGHT)
            sig = Text(sentido, font=FUENTE_TEXTO, color=TENUE, font_size=18)
            sig.move_to([x_sig, y, 0], aligned_edge=LEFT)
            filas.append(fila)
            rotulos.add(rot)
            significados.add(sig)
            self.play(FadeIn(fila, shift=RIGHT * 0.2), FadeIn(rot), FadeIn(sig), run_time=0.35)

        regla = Line([x_bits - 2.4, -0.75, 0], [x_bits + 2.4, -0.75, 0])
        regla.set_stroke(TENUE, width=2)
        resultado = FilaBits(
            range(n), n, lado=lado, paso=paso, color=DESTACADO, con_indices=True
        )
        resultado.move_to([x_bits, -1.2, 0])
        rot_res = Text("js", font=FUENTE_MONO, color=DESTACADO, font_size=21)
        rot_res.move_to([x_rot, -1.2, 0], aligned_edge=RIGHT)
        cuantos = Text("9 posibles", font=FUENTE_TEXTO, color=DESTACADO, font_size=18)
        cuantos.move_to([x_sig, -1.2, 0], aligned_edge=LEFT)
        self.play(Create(regla), run_time=0.35)
        self.play(FadeIn(resultado), FadeIn(rot_res), FadeIn(cuantos), run_time=0.55)

        # Primero de a una, para que se vea que cada mascara tacha candidatos.
        etapas = etapas_interseccion(n)
        foco = None
        for fila, quedan in zip(filas, etapas):
            nuevo_foco = SurroundingRectangle(
                fila.celdas, color=ACENTO_2, buff=0.08, stroke_width=2.5
            )
            nuevo_foco.round_corners(0.08)
            if foco is None:
                self.play(Create(nuevo_foco), run_time=0.25)
            else:
                self.play(ReplacementTransform(foco, nuevo_foco), run_time=0.25)
            foco = nuevo_foco
            texto = f"{len(quedan)} posibles" if len(quedan) != 1 else f"queda j = {quedan[0]}"
            nuevo_cuantos = Text(
                texto,
                font=FUENTE_TEXTO,
                color=DESTACADO if len(quedan) != 1 else POSITIVO,
                font_size=18,
            )
            nuevo_cuantos.move_to([x_sig, -1.2, 0], aligned_edge=LEFT)
            self.play(
                *resultado.animar_a(quedan),
                ReplacementTransform(cuantos, nuevo_cuantos),
                run_time=0.38,
            )
            cuantos = nuevo_cuantos
        self.play(FadeOut(foco), run_time=0.3)
        self.wait(0.4)

        # Y el remate: no son cuatro pasos, es una sola linea.
        linea = Text(
            "js = dif[L] & dif[i] & dp[i+1] & dpT[R]",
            font=FUENTE_MONO,
            color=DESTACADO,
            font_size=24,
        )
        linea.move_to([0, -2.55, 0])
        marco = SurroundingRectangle(linea, color=DESTACADO, buff=0.22, stroke_width=2.5)
        marco.round_corners(0.12)
        self.play(FadeIn(linea, shift=UP * 0.15), Create(marco), run_time=0.8)
        una = subtitulo("una sola operación", tam=23).set_color(POSITIVO)
        una.next_to(marco, DOWN, buff=0.25)
        self.play(FadeIn(una), Flash(resultado, color=POSITIVO, line_length=0.25), run_time=0.7)
        self.wait(1.2)
        desvanecer_todo(self, tiempo=0.6)

        # Los dos detalles del codigo que salen de tener el DP como mascaras.
        cierre = VGroup(
            subtitulo("dp[L] guarda la fila (los R válidos) y dpT[R] la traspuesta", tam=26),
            subtitulo("(los L-1 válidos): hay que leer el DP por fila y por columna.", tam=26),
        ).arrange(DOWN, buff=0.2)
        cierre.move_to([0, 1.1, 0])
        truco = Text("dpT[R] |= (1 << L) >> 1", font=FUENTE_MONO, color=DESTACADO, font_size=27)
        truco.move_to([0, -0.5, 0])
        nota = subtitulo("da 0 justo para L = 0: el caso sin L-1, sin ningún if.", tam=25)
        nota.next_to(truco, DOWN, buff=0.45)
        self.play(FadeIn(cierre, shift=UP * 0.15), run_time=0.8)
        self.play(FadeIn(truco, scale=1.15), run_time=0.6)
        self.play(FadeIn(nota, shift=UP * 0.15), run_time=0.6)
        self.wait(1.1)
        desvanecer_todo(self, tiempo=0.6)

    # ------------------------------------------------------------------ #

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.35, tam_fuente=17)
        self.panel.to_edge(LEFT, buff=0.35)
        self.panel.shift(UP * 0.9)
        self.panel.aparecer(self)

        self.vars = PanelVariables(["largo", "L", "R", "i", "j"], tam=22)
        self.vars.move_to([1.45, -2.15, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.7)

        self.terminal = Terminal(ancho=4.3, alto=1.7)
        self.terminal.move_to([4.85, -2.15, 0])
        self.terminal.mostrar_marco(self)

        self.pir: Piramide | None = None
        self.wait(0.2)

    def _montar_piramide(self, s: str) -> Piramide:
        if self.pir is not None:
            self.play(FadeOut(self.pir), run_time=0.4)
        pir = Piramide(s)
        pir.move_to([3.85, 1.35, 0])
        self.pir = pir
        self.play(FadeIn(pir, shift=UP * 0.15, lag_ratio=0.03), run_time=0.9)
        return pir

    # ------------------------------------------------------------------ #

    def correr_caso(self, archivo: str, s: str, esperado: str) -> None:
        rotulo = subtitulo(f"caso {archivo}", tam=24).move_to([3.85, 3.55, 0])
        self.play(FadeIn(rotulo, shift=DOWN * 0.15), run_time=0.5)

        self.terminal.limpiar(self)
        self.terminal.escribir_entrada(self, s)
        pir = self._montar_piramide(s)
        ok, testigo = analizar(s)

        # Que no queden valores del caso anterior colgando en el panel.
        for nombre in ("L", "R", "i", "j"):
            self.vars.asignar(self, nombre, "-", color=TENUE, tiempo=0.12)

        n = len(s)
        self.panel.ir_a(self, L_DIF, tiempo=0.4)
        self.panel.ir_a(self, L_DP, tiempo=0.35)

        detalladas = {(0, 3), (1, 3), (1, 6), (0, 9)} if esperado == "S" else {(0, 3)}
        for largo in range(3, n + 1, 3):
            self.panel.ir_a(self, L_LARGO, tiempo=0.35)
            self.vars.asignar(self, "largo", largo, color=ACENTO, tiempo=0.3)
            rapidas = []
            for L in range(n - largo + 1):
                if (L, largo) in detalladas:
                    self.paso_detallado(pir, s, L, largo, ok, testigo)
                else:
                    rapidas.append(pir.encender(pir.celdas[(L, largo)], ok[(L, largo)]))
            if rapidas:
                self.play(
                    AnimationGroup(*rapidas, lag_ratio=0.12),
                    run_time=max(0.6, 0.16 * len(rapidas)),
                )
            self.wait(0.2)

        salida = "S" if ok[(0, n)] else "N"
        assert salida == esperado, f"{archivo}: se esperaba {esperado}, salio {salida}"

        self.panel.ir_a(self, L_RET, tiempo=0.45)
        self.terminal.escribir_salida(self, salida, color=POSITIVO if salida == "S" else NEGATIVO)
        tilde = tilde_ok().next_to(self.terminal.texto_out, RIGHT, buff=0.5)
        self.play(FadeIn(tilde, scale=1.5), Flash(tilde, color=POSITIVO), run_time=0.7)
        self.wait(0.9)
        self.play(FadeOut(rotulo), FadeOut(tilde), run_time=0.4)

    def paso_detallado(
        self,
        pir: Piramide,
        s: str,
        L: int,
        largo: int,
        ok: dict[tuple[int, int], bool],
        testigo: dict[tuple[int, int], tuple[int, int]],
    ) -> None:
        """Una celda del DP, siguiendo el codigo linea por linea."""
        R = L + largo
        self.panel.ir_a(self, L_L, tiempo=0.3)
        self.vars.asignar(self, "L", L, color=ACENTO, tiempo=0.25)
        self.panel.ir_a(self, L_R, tiempo=0.3)
        self.vars.asignar(self, "R", R, color=ACENTO, tiempo=0.25)

        marco = pir.marco_ventana(L, largo)
        self.play(Create(marco), run_time=0.45)

        self.panel.ir_a(self, L_CAND, tiempo=0.3)
        self.panel.ir_a(self, L_WHILE, tiempo=0.3)
        self.panel.ir_a(self, L_I, tiempo=0.3)

        celda = pir.celdas[(L, largo)]
        if not ok[(L, largo)]:
            self.vars.asignar(self, "i", "-", color=TENUE, tiempo=0.25)
            self.vars.asignar(self, "j", "-", color=TENUE, tiempo=0.25)
            self.panel.ir_a(self, L_JS, tiempo=0.3)
            self.panel.ir_a(self, L_IF, tiempo=0.3)
            self.play(pir.encender(celda, False), run_time=0.45)
            self.play(FadeOut(marco), run_time=0.3)
            return

        i, j = testigo[(L, largo)]
        self.vars.asignar(self, "i", i, color=DESTACADO, tiempo=0.3)
        self.panel.ir_a(self, L_JS, tiempo=0.3)
        self.vars.asignar(self, "j", j, color=DESTACADO, tiempo=0.3)

        arcos = VGroup(pir.arco(L, i), pir.arco(i, j))
        huecos = VGroup(pir.corchete(L + 1, i), pir.corchete(i + 1, j), pir.corchete(j + 1, R))
        socios = VGroup(*[pir.fichas[k] for k in (L, i, j)])
        self.play(Create(arcos), run_time=0.6)
        if len(huecos.submobjects):
            self.play(Create(huecos), run_time=0.5)
        self.play(Flash(socios, color=DESTACADO, line_length=0.22), run_time=0.5)

        self.panel.ir_a(self, L_IF, tiempo=0.3)
        self.panel.ir_a(self, L_SET, tiempo=0.3)
        self.play(pir.encender(celda, True), run_time=0.5)
        self.panel.ir_a(self, L_BREAK, tiempo=0.3)
        self.wait(0.35)
        self.play(FadeOut(arcos), FadeOut(huecos), FadeOut(marco), run_time=0.4)

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("Jugando TAPum", tam=40),
            subtitulo(
                "La primera ficha del rango elige dos socios y parte el resto en tres huecos.",
                tam=27,
            ),
            subtitulo("2 casos de ejemplo, 2 aciertos.", tam=26),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.3)
        self.play(FadeIn(cierre[2]), run_time=0.6)
        self.wait(1.2)
        self.play(FadeOut(cierre), run_time=0.8)
