"""Animacion del Problema I - "Incertidumbre en el torneo" (TAP 2026).

Render:
    uv run manim render -qh I/animacion.py ProblemaI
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
    Create,
    FadeIn,
    FadeOut,
    Flash,
    Line,
    Rectangle,
    Scene,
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
    desvanecer_todo,
    portada,
    subtitulo,
    tiempo_de_lectura,
    titulo,
)

configurar()

CODIGO = """def resolver(n, k):
    if k == 1:
        return "S"
    if n == 2:
        return "S" if k % 2 == 1 else "N"
    return "N"

n, k = map(int, input().split())
print(resolver(n, k))"""

# Indices (0-based) de las lineas del panel de codigo.
L_DEF = 0
L_IF_K1 = 1
L_RET_S1 = 2
L_IF_N2 = 3
L_RET_N2 = 4
L_RET_N = 5
L_LEER = 7
L_IMPRIMIR = 8

# (archivo, (n, k), esperado, rondas -> jugador que gana esa ronda (0-indexado))
CASOS = [
    ("I1.in", (2, 1), "S", [0]),
    ("I2.in", (3, 2), "N", [0, 2]),
]

COLOR_DE = {"S": POSITIVO, "N": NEGATIVO}

ENUNCIADO = [
    (
        None,
        "Un grupo de N amigos se ha reunido para jugar un torneo de su videojuego "
        "favorito. El torneo consiste en K rondas independientes. En cada ronda, "
        "exactamente un participante gana y recibe un punto. Al finalizar todas las "
        "rondas, el jugador con la mayor puntuacion es declarado campeon.",
    ),
    (
        None,
        "Debido a la alta competitividad del grupo, existe una gran incertidumbre: "
        "si al final de las rondas no hay un unico ganador, debido a un empate en el "
        "primer lugar entre dos o mas personas, el torneo se considera un fracaso y "
        "termina en tristeza.",
    ),
    (
        None,
        "Dados N y K, tu tarea es determinar si los jugadores pueden estar seguros "
        "de que siempre habra un unico campeon, sin importar el resultado de cada "
        "ronda, o si por el contrario, existe el riesgo de que el torneo termine en "
        "un empate.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "Una linea con dos enteros N y K (2 <= N <= 10^9, 1 <= K <= 10^9), el "
        "numero de jugadores y el numero de rondas, respectivamente.",
    ),
    (
        "Salida",
        "Una linea con el caracter 'S' si los jugadores tienen la felicidad "
        "asegurada (es imposible que haya un empate en el primer lugar), o 'N' si "
        "existe el riesgo de terminar en tristeza (existe al menos un escenario "
        "donde ocurra un empate en el puntaje maximo).",
    ),
]

EJEMPLOS_ENUNCIADO = [("2 1", "S"), ("3 2", "N")]


def tilde_ok() -> VGroup:
    """Un tilde dibujado a mano (no dependemos de que la fuente tenga el glifo)."""
    trazo_corto = Line([-0.18, 0.02, 0], [-0.05, -0.15, 0])
    trazo_largo = Line([-0.05, -0.15, 0], [0.22, 0.22, 0])
    return VGroup(trazo_corto, trazo_largo).set_stroke(POSITIVO, width=6)


def cruz_no() -> VGroup:
    """Una cruz dibujada a mano, para marcar el empate (el 'N')."""
    a = Line([-0.16, -0.16, 0], [0.16, 0.16, 0])
    b = Line([-0.16, 0.16, 0], [0.16, -0.16, 0])
    return VGroup(a, b).set_stroke(NEGATIVO, width=6)


class TorresPuntaje(VGroup):
    """N columnas de puntaje: una por jugador, que crecen ronda a ronda.

    Es el dibujo central del problema: los puntos de cada ronda se apilan en
    la columna del jugador que la gano, y lo que importa es si al final la
    columna mas alta es una sola o hay dos (o mas) empatadas en la cima.
    """

    def __init__(
        self,
        n: int,
        separacion: float = 1.5,
        ancho_bloque: float = 0.7,
        alto_bloque: float = 0.42,
    ):
        super().__init__()
        self.n = n
        self.ancho_bloque = ancho_bloque
        self.alto_bloque = alto_bloque
        self.alturas = [0] * n
        self.columnas: list[VGroup] = [VGroup() for _ in range(n)]
        xs = [(-(n - 1) / 2 + i) * separacion for i in range(n)]

        # Las bases quedan como mobjects propios: una vez que el VGroup se
        # mueva con .move_to(), consultamos su posicion ABSOLUTA (get_center)
        # en vez de guardar coordenadas fijas, que quedarian desactualizadas.
        self.bases_lista: list[Line] = []
        bases = VGroup()
        etiquetas = VGroup()
        for i in range(n):
            base = Line(
                LEFT * ancho_bloque / 2, RIGHT * ancho_bloque / 2,
                color=TENUE, stroke_width=3,
            ).move_to([xs[i], 0, 0])
            etiqueta = Text(
                f"j{i + 1}", font=FUENTE_MONO, color=TENUE, font_size=22
            ).next_to(base, DOWN, buff=0.18)
            bases.add(base)
            etiquetas.add(etiqueta)
            self.bases_lista.append(base)
        self.bases = bases
        self.etiquetas = etiquetas
        self.add(bases, etiquetas)
        for col in self.columnas:
            self.add(col)

    def aparecer(self, escena: Scene, tiempo: float = 0.8) -> None:
        escena.play(
            Create(self.bases), FadeIn(self.etiquetas, shift=UP * 0.1), run_time=tiempo
        )

    def sumar(self, escena: Scene, jugador: int, color=ACENTO, tiempo: float = 0.45):
        """Apila un bloque nuevo (una ronda ganada) en la columna `jugador`."""
        h = self.alturas[jugador]
        x, y0, _ = self.bases_lista[jugador].get_center()
        bloque = Rectangle(
            width=self.ancho_bloque,
            height=self.alto_bloque,
            stroke_color=TINTA,
            stroke_width=1.5,
            fill_color=color,
            fill_opacity=0.85,
        ).move_to([x, y0 + self.alto_bloque * (h + 0.5), 0])
        self.columnas[jugador].add(bloque)
        self.add(bloque)
        self.alturas[jugador] += 1
        escena.play(FadeIn(bloque, shift=UP * 0.25), run_time=tiempo)
        return bloque

    def marco_de(self, jugador: int, color=DESTACADO) -> Rectangle:
        h = self.alturas[jugador]
        x, y0, _ = self.bases_lista[jugador].get_center()
        return Rectangle(
            width=self.ancho_bloque + 0.14,
            height=max(h, 1) * self.alto_bloque + 0.14,
            stroke_color=color,
            stroke_width=4,
            fill_opacity=0,
        ).move_to([x, y0 + max(h, 1) * self.alto_bloque / 2, 0])

    def resaltar_maximos(self, escena: Scene, color=DESTACADO):
        """Encuadra la(s) columna(s) que llegan a la altura maxima."""
        maxh = max(self.alturas)
        ganadores = [i for i, h in enumerate(self.alturas) if h == maxh]
        marcos = VGroup(*[self.marco_de(i, color=color) for i in ganadores])
        self.add(marcos)
        escena.play(*[Create(m) for m in marcos], run_time=0.6)
        return ganadores, marcos


class ProblemaI(Scene):
    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.armar_tablero()
        for archivo, entrada, esperado, rondas in CASOS:
            self.correr_caso(archivo, entrada, esperado, rondas)
        self.cerrar()

    # ------------------------------------------------------------------ #

    def presentar(self) -> None:
        placa = portada(
            "I",
            "Incertidumbre en el torneo",
            "arma vos el empate: falla solo con 1 ronda, o 2 jugadores y total impar",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=0.9)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema I - Incertidumbre en el torneo", ENUNCIADO)
        relato.mostrar(self)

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
        self.wait(tiempo_de_lectura(formato.texto_plano) + 2.5)
        self.play(FadeOut(pagina), run_time=0.6)

    def explicar_idea(self) -> None:
        enunciado = subtitulo(
            "K rondas, cada una la gana quien sea. Vos elegis los resultados.",
            tam=27,
        ).to_edge(UP, buff=0.7)
        pregunta = subtitulo(
            "¿Podes armar siempre un empate en el primer puesto?", tam=27
        ).next_to(enunciado, DOWN, buff=0.3)
        self.play(Write(enunciado), run_time=1.1)
        self.play(FadeIn(pregunta, shift=UP * 0.2), run_time=0.7)
        self.wait(0.3)

        # --- Paso 1: K = 1, un solo punto para repartir. ------------------
        paso1 = subtitulo("con 1 sola ronda...", tam=26).move_to([0, 1.5, 0])
        torres1 = TorresPuntaje(3, separacion=1.5, ancho_bloque=0.7, alto_bloque=0.4)
        torres1.move_to([0, -0.6, 0])
        self.play(FadeIn(paso1, shift=UP * 0.15), run_time=0.5)
        torres1.aparecer(self, tiempo=0.6)
        self.wait(0.2)
        torres1.sumar(self, 0, color=ACENTO)
        torres1.resaltar_maximos(self)
        conclusion1 = subtitulo(
            "gana uno solo: siempre hay un unico maximo", tam=25
        ).next_to(torres1, DOWN, buff=0.65)
        self.play(FadeIn(conclusion1, shift=UP * 0.15), run_time=0.6)
        self.wait(1.2)
        self.play(FadeOut(VGroup(paso1, torres1, conclusion1)), run_time=0.5)

        # --- Paso 2: N = 2, el total hay que partirlo a la mitad. --------
        paso2 = subtitulo(
            "con 2 jugadores, hay que partir K al medio...", tam=26
        ).move_to([0, 1.5, 0])
        torres2 = TorresPuntaje(2, separacion=1.7, ancho_bloque=0.8, alto_bloque=0.38)
        torres2.move_to([0, -0.6, 0])
        self.play(FadeIn(paso2, shift=UP * 0.15), run_time=0.5)
        torres2.aparecer(self, tiempo=0.6)
        for j in [0, 1, 0]:  # 3 rondas: reparto parejo, sobra 1 en la col. 0
            torres2.sumar(self, j, color=ACENTO, tiempo=0.35)
        brecha = Line(
            torres2.marco_de(1).get_top(), torres2.marco_de(0).get_top(),
            color=NEGATIVO, stroke_width=3,
        ).shift(UP * 0.15)
        self.play(Create(brecha), run_time=0.4)
        conclusion2 = subtitulo(
            "total impar: siempre queda 1 de diferencia", tam=25
        ).next_to(torres2, DOWN, buff=0.65)
        self.play(FadeIn(conclusion2, shift=UP * 0.15), run_time=0.6)
        self.wait(1.0)
        self.play(FadeOut(brecha), FadeOut(conclusion2), run_time=0.3)

        torres2.sumar(self, 1, color=ACENTO, tiempo=0.35)  # 4ta ronda: empareja
        torres2.resaltar_maximos(self)
        conclusion2b = subtitulo(
            "total par: se puede empatar", tam=25
        ).next_to(torres2, DOWN, buff=0.65)
        self.play(FadeIn(conclusion2b, shift=UP * 0.15), run_time=0.6)
        self.wait(1.2)
        self.play(FadeOut(VGroup(paso2, torres2, conclusion2b)), run_time=0.5)

        # --- Paso 3: N >= 3, un tercero absorbe el sobrante. --------------
        paso3 = subtitulo(
            "con 3 o mas jugadores, un tercero absorbe el sobrante...", tam=25
        ).move_to([0, 1.5, 0])
        torres3 = TorresPuntaje(3, separacion=1.5, ancho_bloque=0.7, alto_bloque=0.36)
        torres3.move_to([0, -0.6, 0])
        self.play(FadeIn(paso3, shift=UP * 0.15), run_time=0.5)
        torres3.aparecer(self, tiempo=0.6)
        for j in [0, 1, 2, 0, 1]:  # 5 rondas: 2 y 2 parejo, el impar va al 3ro
            torres3.sumar(self, j, color=ACENTO, tiempo=0.3)
        torres3.resaltar_maximos(self)
        conclusion3 = subtitulo(
            "empatan los dos primeros: el tercero no llega a pasarlos", tam=24
        ).next_to(torres3, DOWN, buff=0.65)
        self.play(FadeIn(conclusion3, shift=UP * 0.15), run_time=0.6)
        self.wait(1.3)
        self.play(FadeOut(VGroup(paso3, torres3, conclusion3)), run_time=0.5)

        regla = subtitulo(
            "unico campeon asegurado solo si K=1, o si son 2 jugadores y K es impar",
            tam=26,
        ).move_to([0, -0.3, 0])
        self.play(FadeIn(regla, shift=UP * 0.2), run_time=0.9)
        self.wait(1.8)

        desvanecer_todo(self)

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.3, tam_fuente=18)
        self.panel.to_edge(LEFT, buff=0.5)
        self.panel.shift(UP * 0.15)
        self.panel.aparecer(self)

        self.torres = TorresPuntaje(3, separacion=1.3, ancho_bloque=0.6, alto_bloque=0.32)
        self.torres.move_to([3.6, 1.9, 0])
        self.torres.aparecer(self)

        self.vars = PanelVariables(["n", "k", "resultado"], tam=26)
        self.vars.move_to([2.6, -0.9, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.7)

        self.terminal = Terminal(ancho=5.6, alto=1.8)
        self.terminal.move_to([3.6, -2.9, 0])
        self.terminal.mostrar_marco(self)
        self.wait(0.3)

    # ------------------------------------------------------------------ #

    def correr_caso(
        self,
        archivo: str,
        entrada: tuple[int, int],
        esperado: str,
        rondas: list[int],
    ) -> None:
        n, k = entrada
        rotulo = subtitulo(f"caso {archivo}", tam=24).move_to([2.0, 3.35, 0])
        self.play(FadeIn(rotulo, shift=DOWN * 0.15), run_time=0.5)

        self.terminal.limpiar(self)
        self.terminal.escribir_entrada(self, f"{n} {k}")
        self.panel.ir_a(self, L_LEER)
        self.vars.asignar(self, "n", n, color=ACENTO, tiempo=0.35)
        self.vars.asignar(self, "k", k, color=ACENTO, tiempo=0.35)

        # Redibuja las torres con exactamente n columnas para este caso.
        self.play(FadeOut(self.torres), run_time=0.3)
        self.torres = TorresPuntaje(n, separacion=1.3, ancho_bloque=0.6, alto_bloque=0.32)
        self.torres.move_to([3.6, 1.9, 0])
        self.torres.aparecer(self, tiempo=0.4)

        for jugador in rondas:
            self.torres.sumar(self, jugador, color=ACENTO)

        self.panel.ir_a(self, L_IF_K1, tiempo=0.4)
        if k == 1:
            self.panel.ir_a(self, L_RET_S1, tiempo=0.4)
        else:
            self.panel.ir_a(self, L_IF_N2, tiempo=0.4)
            self.panel.ir_a(
                self, L_RET_N2 if n == 2 else L_RET_N, tiempo=0.4
            )

        ganadores, _ = self.torres.resaltar_maximos(self)
        salida = "S" if len(ganadores) == 1 else "N"
        color = COLOR_DE[salida]
        self.vars.asignar(self, "resultado", f'"{salida}"', color=color, tiempo=0.5)
        self.panel.ir_a(self, L_IMPRIMIR, tiempo=0.4)
        self.terminal.escribir_salida(self, salida, color=color)

        assert salida == esperado, f"{archivo}: se esperaba {esperado}, salio {salida}"
        marca = tilde_ok() if salida == "S" else cruz_no()
        marca.next_to(self.terminal.texto_out, RIGHT, buff=0.6)
        self.play(FadeIn(marca, scale=1.5), Flash(marca, color=color), run_time=0.7)
        self.wait(1.0)

        self.play(FadeOut(rotulo), FadeOut(marca), run_time=0.4)

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("Incertidumbre en el torneo", tam=36),
            subtitulo(
                "El empate depende de si hay margen para armar dos torres iguales.",
                tam=27,
            ),
            subtitulo("2 casos de ejemplo, 2 aciertos.", tam=26),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.2)
        self.play(FadeIn(cierre[2]), run_time=0.6)
        self.wait(1.6)
        self.play(FadeOut(cierre), run_time=0.8)
