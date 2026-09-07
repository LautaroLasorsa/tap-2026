"""Animacion del Problema K - "Kilogramos excedidos" (TAP 2026).

Render:
    uv run manim render -qh K/animacion.py ProblemaK
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from manim import (  # noqa: E402
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    Line,
    Rotate,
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

TAU9 = 2 * math.pi / 9  # un paso de ruedita = 1/9 de vuelta

CODIGO = """def resolver(digitos):
    return [(5 * r) % 9 for r in digitos]


n = int(input())
digitos = list(map(int, input().split()))
print(*resolver(digitos))"""

# Indices (0-based) de las lineas del panel de codigo.
L_DEF = 0
L_RETURN = 1
L_LEER_N = 4
L_LEER_DIGITOS = 5
L_IMPRIMIR = 6

CASOS = [
    ("K1.in", [2, 0, 2, 6], [1, 0, 1, 3]),
    ("K2.in", [3, 8, 8], [6, 4, 4]),
]

# Enunciado tal cual aparece en el cuaderno de problemas.
ENUNCIADO = [
    (
        None,
        "El abuelo Laino se esta preparando nuevamente para conocer otro de sus "
        "lugares sonados, Jujuy. Ya tiene preparada su valija y le puso su candado "
        "de combinacion, que consta de N rueditas, cada una de las cuales contiene "
        "los digitos del 0 al 8 en orden.",
    ),
    (
        None,
        "El candado solo se puede destrabar cuando este puesta la clave. Si una "
        "ruedita muestra el digito d y la giramos a la derecha, pasa a mostrar "
        "d + 1 (salvo en el 8, que pasa al 0). Si la giramos a la izquierda, pasa "
        "a mostrar d - 1 (salvo en el 0, que pasa al 8).",
    ),
    (
        None,
        "Laino tenia puesta la combinacion, y para trabar el candado de nuevo "
        "queria llevarlo a todos ceros: si una ruedita mostraba el digito d, "
        "debia girarla d veces a la izquierda. Como confunde izquierda con "
        "derecha, la giro d veces a la derecha en su lugar.",
    ),
    (
        None,
        "En el aeropuerto la valija superaba el peso permitido y hay que abrirla, "
        "pero Laino olvido la combinacion. Viendo solo como quedo el candado "
        "despues de su confusion, hay que reconstruir la clave original.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "Un entero N (1 <= N <= 100) y luego N digitos R1..RN (0 <= Ri <= 8), lo "
        "que muestra cada ruedita. Al menos un digito es distinto de 0.",
    ),
    (
        "Salida",
        "Una linea con N digitos: la combinacion inicial de Laino (es unica).",
    ),
]

EJEMPLOS_ENUNCIADO = [("4\n2 0 2 6", "1 0 1 3"), ("3\n3 8 8", "6 4 4")]


def tilde_ok() -> VGroup:
    """Un tilde dibujado a mano (no dependemos de que la fuente tenga el glifo)."""
    trazo_corto = Line([-0.18, 0.02, 0], [-0.05, -0.15, 0])
    trazo_largo = Line([-0.05, -0.15, 0], [0.22, 0.22, 0])
    return VGroup(trazo_corto, trazo_largo).set_stroke(POSITIVO, width=6)


def _angulo(d: int) -> float:
    """Angulo del digito d sobre el circulo: 0 arriba, crece en sentido horario."""
    return math.pi / 2 - d * TAU9


class Ruedita(VGroup):
    """Una ruedita del candado: circulo de 9 posiciones y una aguja que apunta
    al digito que se esta mostrando. Girar a la derecha = sentido horario
    (digito + 1); girar a la izquierda = sentido antihorario (digito - 1).
    """

    def __init__(
        self,
        radio: float = 1.3,
        mostrar_digitos: bool = True,
        color_aguja=ACENTO,
        tam_digito: float = 20,
    ):
        super().__init__()
        self.radio = radio
        self.digito_actual = 0

        self.circulo = Circle(radius=radio, color=TENUE, stroke_width=2)
        self.marcas = VGroup()
        self.etiquetas: dict[int, Text] = {}
        for d in range(9):
            p = self._punto_local(d)
            marca = Line(p * 0.86, p * 0.98, color=TENUE, stroke_width=2)
            self.marcas.add(marca)
            if mostrar_digitos:
                etq = Text(str(d), font=FUENTE_MONO, color=TENUE, font_size=tam_digito)
                etq.move_to(p * 1.28)
                self.etiquetas[d] = etq
                self.marcas.add(etq)

        punta = self._punto_local(0) * 0.8
        self.aguja = VGroup(
            Line(ORIGIN, punta, color=color_aguja, stroke_width=5),
            Dot(punta, radius=radio * 0.09, color=color_aguja),
        )
        self.add(self.circulo, self.marcas, self.aguja)

    def _punto_local(self, d: int) -> np.ndarray:
        ang = _angulo(d)
        return self.radio * np.array([math.cos(ang), math.sin(ang), 0])

    def resaltar_digito(self, d: int, color=TINTA) -> None:
        if d in self.etiquetas:
            self.etiquetas[d].set_color(color)

    def girar_un_paso(self, escena: Scene, derecha: bool, tiempo: float = 0.22) -> None:
        """Un solo giro fisico (para explicar la idea)."""
        signo = -1 if derecha else 1  # Rotate: angulo positivo = antihorario
        self.digito_actual = (self.digito_actual + (1 if derecha else -1)) % 9
        escena.play(
            Rotate(self.aguja, angle=signo * TAU9, about_point=self.circulo.get_center()),
            run_time=tiempo,
        )

    def saltar_a(self, escena: Scene, d: int, tiempo: float = 0.6) -> None:
        """Salta por el camino mas corto a la posicion d (para seguir el codigo)."""
        delta = (d - self.digito_actual) % 9
        if delta > 4:
            delta -= 9
        ang = -delta * TAU9
        escena.play(
            Rotate(self.aguja, angle=ang, about_point=self.circulo.get_center()),
            run_time=tiempo,
        )
        self.digito_actual = d


class FilaRueditas(VGroup):
    """El candado completo de un caso: una ruedita chica por digito, con su
    valor mostrado debajo (arranca en R_i, y salta a d_i durante la traza)."""

    def __init__(self, entrada: list[int], radio: float = 0.62):
        super().__init__()
        self.rueditas: list[Ruedita] = []
        self.etiquetas: list[Text] = []
        fila = VGroup()
        for r in entrada:
            r_ = Ruedita(radio=radio, mostrar_digitos=False, color_aguja=ACENTO)
            etiqueta = Text(str(r), font=FUENTE_MONO, color=ACENTO, font_size=22)
            columna = VGroup(r_, etiqueta).arrange(DOWN, buff=0.18)
            self.rueditas.append(r_)
            self.etiquetas.append(etiqueta)
            fila.add(columna)
        fila.arrange(RIGHT, buff=0.45)
        self.add(fila)
        self.fila = fila
        # Las agujas arrancan ya apuntando al digito de entrada (sin animar):
        # es el estado inicial que da el enunciado, no algo que "sucede".
        for r_, valor in zip(self.rueditas, entrada):
            ang = _angulo(valor) - _angulo(0)
            r_.aguja.rotate(ang, about_point=r_.circulo.get_center())
            r_.digito_actual = valor

    def actualizar(self, escena: Scene, i: int, d: int, tiempo: float = 0.6) -> None:
        rueda = self.rueditas[i]
        vieja = self.etiquetas[i]
        nueva = Text(str(d), font=FUENTE_MONO, color=DESTACADO, font_size=22)
        nueva.move_to(vieja)
        escena.play(
            rueda.aguja.animate.set_color(DESTACADO),
            FadeOut(vieja, shift=UP * 0.1),
            FadeIn(nueva, shift=UP * 0.1),
            run_time=tiempo * 0.4,
        )
        rueda.saltar_a(escena, d, tiempo=tiempo)
        self.etiquetas[i] = nueva
        self.remove(vieja)
        self.add(nueva)


class ProblemaK(Scene):
    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.armar_tablero()
        for archivo, entrada, esperado in CASOS:
            self.correr_caso(archivo, entrada, esperado)
        self.cerrar()

    # ------------------------------------------------------------------ #

    def presentar(self) -> None:
        placa = portada(
            "K",
            "Kilogramos excedidos",
            "duplicar es invertible modulo 9",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=0.9)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema K - Kilogramos excedidos", ENUNCIADO)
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
            "Cada ruedita tiene 9 posiciones: 0 a 8. Derecha suma 1, izquierda resta 1.",
            tam=26,
        ).to_edge(UP, buff=0.7)
        self.play(Write(enunciado), run_time=1.1)

        rueda = Ruedita(radio=1.7, color_aguja=ACENTO).move_to([-3.3, -0.6, 0])
        self.play(Create(rueda.circulo), FadeIn(rueda.marcas, lag_ratio=0.05), run_time=1.0)
        self.play(GrowFromCenter(rueda.aguja), run_time=0.5)

        etq_d = Text("d = 1", font=FUENTE_MONO, color=ACENTO, font_size=28)
        etq_d.next_to(rueda, DOWN, buff=0.35)
        rueda.digito_actual = 1
        rueda.aguja.rotate(_angulo(1) - _angulo(0), about_point=rueda.circulo.get_center())
        self.play(FadeIn(etq_d, shift=UP * 0.2), run_time=0.6)
        self.wait(0.4)

        # Lo que Laino queria hacer: girar 1 vez a la izquierda -> llega a 0.
        deseo = subtitulo("queria girar 1 vez a la izquierda...", tam=24).move_to(
            [2.6, 1.6, 0]
        )
        self.play(FadeIn(deseo, shift=UP * 0.15), run_time=0.6)
        rueda.girar_un_paso(self, derecha=False, tiempo=0.5)
        resultado_ok = subtitulo("...y llegar a 0.", tam=24).next_to(deseo, DOWN, buff=0.2)
        self.play(FadeIn(resultado_ok, shift=UP * 0.15), run_time=0.5)
        self.wait(0.7)
        self.play(FadeOut(deseo), FadeOut(resultado_ok), run_time=0.4)

        # Vuelve a d=1 y muestra la confusion: gira a la derecha en su lugar.
        rueda.digito_actual = 0
        self.play(
            Rotate(rueda.aguja, angle=_angulo(1) - _angulo(0), about_point=rueda.circulo.get_center()),
            run_time=0.5,
        )
        rueda.digito_actual = 1
        confusion = subtitulo("pero confunde izquierda con derecha...", tam=24).move_to(
            [2.6, 1.6, 0]
        )
        self.play(FadeIn(confusion, shift=UP * 0.15), run_time=0.6)
        rueda.girar_un_paso(self, derecha=True, tiempo=0.5)
        resultado_mal = subtitulo(
            "...y termina mostrando un 2.", tam=24
        ).next_to(confusion, DOWN, buff=0.2)
        self.play(FadeIn(resultado_mal, shift=UP * 0.15), run_time=0.5)
        self.wait(0.8)
        self.play(
            FadeOut(confusion),
            FadeOut(resultado_mal),
            FadeOut(etq_d),
            FadeOut(enunciado),
            run_time=0.5,
        )

        # Generaliza: R = d + d = 2d (mod 9), y como invertir eso.
        formula = Text(
            "R = d + d = 2·d  (mod 9)",
            font=FUENTE_MONO,
            color=DESTACADO,
            font_size=32,
        ).next_to(rueda, RIGHT, buff=1.1).shift(UP * 1.3)
        self.play(Write(formula), run_time=1.0)
        self.wait(0.6)

        pregunta = subtitulo("¿como recuperamos d a partir de R?", tam=26).next_to(
            formula, DOWN, buff=0.4
        )
        self.play(FadeIn(pregunta, shift=UP * 0.2), run_time=0.7)
        self.wait(0.6)

        clave = Text(
            "2 · 5 = 10 = 1  (mod 9)",
            font=FUENTE_MONO,
            color=ACENTO_2,
            font_size=30,
        ).next_to(pregunta, DOWN, buff=0.45)
        self.play(Write(clave), run_time=1.0)
        self.wait(0.4)

        inverso = subtitulo("5 es el inverso de 2: multiplicar por 5 deshace el doble.", tam=22).next_to(
            clave, DOWN, buff=0.3
        )
        self.play(FadeIn(inverso, shift=UP * 0.2), run_time=0.7)
        self.wait(0.5)

        final = Text(
            "d = 5·R mod 9",
            font=FUENTE_MONO,
            color=POSITIVO,
            font_size=34,
        ).next_to(inverso, DOWN, buff=0.45)
        self.play(Write(final), run_time=1.0)
        self.wait(0.5)

        verificacion = subtitulo("con R = 2:  5·2 = 10 = 1 (mod 9).  ¡el d de antes!", tam=22).next_to(
            final, DOWN, buff=0.3
        )
        self.play(FadeIn(verificacion, shift=UP * 0.2), run_time=0.7)
        self.wait(1.3)

        desvanecer_todo(self)

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.3, tam_fuente=18)
        self.panel.to_edge(LEFT, buff=0.5)
        self.panel.shift(UP * 0.15)
        self.panel.aparecer(self)

        rotulo_candado = subtitulo("el candado", tam=22).move_to([3.1, 2.6, 0])
        self.play(FadeIn(rotulo_candado, shift=DOWN * 0.15), run_time=0.5)
        self.rotulo_candado = rotulo_candado
        self.hueco_candado = [3.1, 1.15, 0]

        self.vars = PanelVariables(["n", "i", "r", "d"], tam=24)
        self.vars.move_to([2.0, -1.15, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.7)

        self.terminal = Terminal(ancho=5.6, alto=1.7)
        self.terminal.move_to([3.6, -3.1, 0])
        self.terminal.mostrar_marco(self)
        self.wait(0.3)

    # ------------------------------------------------------------------ #

    def correr_caso(self, archivo: str, entrada: list[int], esperado: list[int]) -> None:
        rotulo = subtitulo(f"caso {archivo}", tam=24).move_to([2.0, 3.35, 0])
        self.play(FadeIn(rotulo, shift=DOWN * 0.15), run_time=0.5)

        self.terminal.limpiar(self)
        n = len(entrada)
        entrada_txt = f"{n}\n" + " ".join(str(x) for x in entrada)
        self.terminal.escribir_entrada(self, entrada_txt.replace("\n", " / "))
        self.panel.ir_a(self, L_LEER_N)
        self.vars.asignar(self, "n", n, color=ACENTO, tiempo=0.35)
        self.panel.ir_a(self, L_LEER_DIGITOS, tiempo=0.35)

        fila = FilaRueditas(entrada, radio=0.6)
        if fila.width > 6.6:
            fila.scale_to_fit_width(6.6)
        fila.move_to(self.hueco_candado)
        self.play(FadeIn(fila, shift=UP * 0.2), run_time=0.8)

        self.panel.ir_a(self, L_DEF, tiempo=0.35)
        salida: list[int] = []
        for i, r in enumerate(entrada):
            self.panel.ir_a(self, L_RETURN, tiempo=0.3)
            self.vars.asignar(self, "i", i, color=ACENTO, tiempo=0.3)
            self.vars.asignar(self, "r", r, color=ACENTO, tiempo=0.35)
            d = (5 * r) % 9
            fila.actualizar(self, i, d, tiempo=0.5)
            self.vars.asignar(self, "d", d, color=DESTACADO, tiempo=0.4)
            salida.append(d)

        self.panel.ir_a(self, L_IMPRIMIR, tiempo=0.35)
        texto_salida = " ".join(str(x) for x in salida)
        self.terminal.escribir_salida(self, texto_salida, color=DESTACADO)

        assert salida == esperado, f"{archivo}: se esperaba {esperado}, salio {salida}"
        tilde = tilde_ok()
        tilde.next_to(self.terminal.texto_out, RIGHT, buff=0.6)
        self.play(FadeIn(tilde, scale=1.5), Flash(tilde, color=POSITIVO), run_time=0.7)
        self.wait(0.9)

        self.play(FadeOut(rotulo), FadeOut(tilde), FadeOut(fila), run_time=0.4)

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("Kilogramos excedidos", tam=36),
            subtitulo("R = 2·d (mod 9), y 5 es el inverso de 2 modulo 9.", tam=28),
            subtitulo("2 casos de ejemplo, 2 aciertos.", tam=26),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.2)
        self.play(FadeIn(cierre[2]), run_time=0.6)
        self.wait(1.6)
        self.play(FadeOut(cierre), run_time=0.8)
