"""Animacion del Problema A - "A la mitad" (TAP 2026).

Render:
    uv run manim render -qh A/animacion.py ProblemaA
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
    Arrow,
    Circumscribe,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    Line,
    Scene,
    Text,
    Transform,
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

DURACION = 5 * 3600
MITAD = DURACION // 2

CODIGO = """DURACION = 5 * 3600      # 18000 s
MITAD    = DURACION // 2 #  9000 s

def resolver(h, m, s):
    t = h * 3600 + m * 60 + s
    if t < MITAD:
        return "-"
    if t == MITAD:
        return "="
    return "+"

h, m, s = map(int, input().split())
print(resolver(h, m, s))"""

# Indices (0-based) de las lineas del panel de codigo.
L_T = 4
L_IF_MENOR = 5
L_RET_MENOR = 6
L_IF_IGUAL = 7
L_RET_IGUAL = 8
L_RET_MAYOR = 9
L_LEER = 11
L_IMPRIMIR = 12

CASOS = [
    ("A1.in", (1, 2, 3), "-"),
    ("A2.in", (3, 2, 1), "+"),
    ("A3.in", (2, 30, 0), "="),
]

COLOR_DE = {"-": ACENTO, "=": DESTACADO, "+": NEGATIVO}

# Enunciado tal cual aparece en el cuaderno de problemas, para quien quiera
# leerlo antes de que empecemos a explicarlo.
ENUNCIADO = [
    (
        None,
        "Tu equipo esta participando en el Torneo Argentino de Programacion, una "
        "competencia que dura exactamente 5 horas en total.",
    ),
    (
        None,
        "En la cabeza tenes la voz de tu coach sonando como un rulo de tambor: "
        "“Tienen que hacer reunion de equipo a la mitad. A la mitad, justo a la "
        "mitad de la prueba, se tienen que reunir y discutir la estrategia para la "
        "mitad de competencia que queda.”",
    ),
    (
        None,
        "Desde el comienzo de la prueba, han transcurrido exactamente H horas, M "
        "minutos y S segundos. Tu equipo esta muy nervioso. Tan nervioso, que ninguno "
        "de los integrantes puede hacer mentalmente el calculo de si ya ha pasado la "
        "mitad de la prueba o no, por lo que deben programarlo.",
    ),
    (
        None,
        "Decidir si ha transcurrido mas de la mitad de la prueba, menos de la mitad, o "
        "si estamos justo a la mitad.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "Una linea con tres enteros H, M y S (0 <= H <= 4, 0 <= M <= 59, 0 <= S <= 59).",
    ),
    (
        "Salida",
        "Una linea con un caracter '+' para indicar que ha transcurrido mas de la mitad "
        "de la prueba, '-' para indicar que ha transcurrido menos de la mitad de la "
        "prueba, o '=' para indicar que estamos justo a la mitad de la prueba.",
    ),
]

EJEMPLOS_ENUNCIADO = [("1 2 3", "-"), ("3 1 2", "+"), ("2 30 0", "=")]


def tilde_ok() -> VGroup:
    """Un tilde dibujado a mano (no dependemos de que la fuente tenga el glifo)."""
    trazo_corto = Line([-0.18, 0.02, 0], [-0.05, -0.15, 0])
    trazo_largo = Line([-0.05, -0.15, 0], [0.22, 0.22, 0])
    return VGroup(trazo_corto, trazo_largo).set_stroke(POSITIVO, width=6)


class LineaTiempo(VGroup):
    """Regla de 0 a 5 horas con la marca de la mitad."""

    def __init__(self, largo: float = 6.2):
        super().__init__()
        self.largo = largo
        self.eje = Line(LEFT * largo / 2, RIGHT * largo / 2, color=TENUE, stroke_width=3)
        self.add(self.eje)

        self.marcas = VGroup()
        for hora in range(6):
            x = self.x_de(hora * 3600)
            marca = Line(UP * 0.13, DOWN * 0.13, color=TENUE, stroke_width=2)
            marca.move_to([x, 0, 0])
            etiqueta = Text(f"{hora}h", font=FUENTE_MONO, color=TENUE, font_size=20)
            etiqueta.next_to(marca, DOWN, buff=0.15)
            self.marcas.add(VGroup(marca, etiqueta))
        self.add(self.marcas)

        x_mitad = self.x_de(MITAD)
        self.marca_mitad = Line(
            UP * 0.42, DOWN * 0.42, color=DESTACADO, stroke_width=5
        ).move_to([x_mitad, 0, 0])
        self.rotulo_mitad = Text(
            "mitad", font=FUENTE_MONO, color=DESTACADO, font_size=22
        ).next_to(self.marca_mitad, UP, buff=0.15)
        self.add(self.marca_mitad, self.rotulo_mitad)

    def x_de(self, segundos: float) -> float:
        return -self.largo / 2 + self.largo * segundos / DURACION

    def punto_de(self, segundos: float):
        return self.eje.get_center() + RIGHT * self.x_de(segundos)


class ProblemaA(Scene):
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
            "A",
            "A la mitad",
            "todo a una sola unidad, y comparar",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=0.9)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema A - A la mitad", ENUNCIADO)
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
        self.wait(tiempo_de_lectura(formato.texto_plano) + 2.5)
        self.play(FadeOut(pagina), run_time=0.6)

    def explicar_idea(self) -> None:
        enunciado = subtitulo(
            "La competencia dura 5 horas. Pasaron H horas, M minutos y S segundos.",
            tam=28,
        ).to_edge(UP, buff=0.9)
        pregunta = subtitulo(
            "¿Estamos antes, justo en, o despues de la mitad?", tam=28
        ).next_to(enunciado, DOWN, buff=0.3)
        self.play(Write(enunciado), run_time=1.2)
        self.play(FadeIn(pregunta, shift=UP * 0.2), run_time=0.8)

        linea = LineaTiempo(largo=9.5).move_to(ORIGIN + DOWN * 0.3)
        self.play(Create(linea.eje), run_time=0.8)
        self.play(FadeIn(linea.marcas, shift=UP * 0.15, lag_ratio=0.15), run_time=1.0)
        self.play(
            GrowFromCenter(linea.marca_mitad), Write(linea.rotulo_mitad), run_time=0.8
        )
        self.wait(0.5)

        # Horas, minutos y segundos son tres numeros; en segundos es uno solo.
        cuentas = VGroup(
            Text("5 h  =  5 · 3600  =  18000 s", font=FUENTE_MONO, color=TINTA, font_size=30),
            Text("mitad  =  18000 // 2  =  9000 s", font=FUENTE_MONO, color=DESTACADO, font_size=30),
        ).arrange(DOWN, buff=0.35)
        cuentas.next_to(linea, DOWN, buff=1.0)
        self.play(Write(cuentas[0]), run_time=1.1)
        self.play(Write(cuentas[1]), run_time=1.1)
        self.wait(0.6)

        formula = Text(
            "t  =  H · 3600  +  M · 60  +  S",
            font=FUENTE_MONO,
            color=ACENTO_2,
            font_size=34,
        )
        formula.move_to(cuentas)
        self.play(FadeOut(cuentas[0]), Transform(cuentas[1], formula), run_time=1.0)
        self.wait(0.4)

        moraleja = subtitulo(
            "Un solo numero contra un solo numero: t vs 9000.", tam=28
        ).next_to(formula, DOWN, buff=0.5)
        self.play(FadeIn(moraleja, shift=UP * 0.2), run_time=0.8)
        self.wait(1.4)

        desvanecer_todo(self)

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.3, tam_fuente=18)
        self.panel.to_edge(LEFT, buff=0.5)
        self.panel.shift(UP * 0.15)
        self.panel.aparecer(self)

        self.linea = LineaTiempo(largo=5.8)
        self.linea.move_to([3.6, 1.9, 0])
        self.play(
            Create(self.linea.eje),
            FadeIn(self.linea.marcas, lag_ratio=0.1),
            GrowFromCenter(self.linea.marca_mitad),
            Write(self.linea.rotulo_mitad),
            run_time=1.0,
        )

        self.vars = PanelVariables(["h", "m", "s", "t"], tam=26)
        self.vars.move_to([2.3, -0.6, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.7)

        self.terminal = Terminal(ancho=5.6, alto=1.8)
        self.terminal.move_to([3.6, -2.7, 0])
        self.terminal.mostrar_marco(self)

        self.marcador = Dot(radius=0.11, color=ACENTO).move_to(self.linea.punto_de(0))
        self.marcador.set_opacity(0)
        self.add(self.marcador)
        self.etiqueta_t = Text(" ", font=FUENTE_MONO, color=ACENTO, font_size=22)
        self.add(self.etiqueta_t)
        self.wait(0.3)

    # ------------------------------------------------------------------ #

    def correr_caso(self, archivo: str, entrada: tuple[int, int, int], esperado: str) -> None:
        h, m, s = entrada
        rotulo = subtitulo(f"caso {archivo}", tam=24).move_to([2.0, 3.35, 0])
        self.play(FadeIn(rotulo, shift=DOWN * 0.15), run_time=0.5)

        self.terminal.limpiar(self)
        self.terminal.escribir_entrada(self, f"{h} {m} {s}")
        self.panel.ir_a(self, L_LEER)
        for nombre, valor in zip("hms", entrada):
            self.vars.asignar(self, nombre, valor, color=ACENTO, tiempo=0.35)

        self.panel.ir_a(self, L_IMPRIMIR, tiempo=0.35)
        self.panel.ir_a(self, L_T, tiempo=0.45)

        cuenta = Text(
            f"{h}·3600 + {m}·60 + {s}",
            font=FUENTE_MONO,
            color=DESTACADO,
            font_size=26,
        ).move_to([3.6, 0.72, 0])
        t = h * 3600 + m * 60 + s
        self.play(FadeIn(cuenta, shift=UP * 0.2), run_time=0.7)
        resultado = Text(
            f"= {t}", font=FUENTE_MONO, color=DESTACADO, font_size=26
        ).next_to(cuenta, RIGHT, buff=0.25)
        self.play(Write(resultado), run_time=0.6)
        self.vars.asignar(self, "t", t, color=DESTACADO, tiempo=0.5)
        self.play(FadeOut(cuenta), FadeOut(resultado), run_time=0.4)

        # El punto viaja hasta su lugar en la linea de tiempo.
        destino = self.linea.punto_de(t)
        nueva_etiqueta = Text(
            str(t), font=FUENTE_MONO, color=ACENTO, font_size=22
        ).move_to(destino + DOWN * 0.78)
        self.marcador.move_to(self.linea.punto_de(0)).set_opacity(1)
        self.play(
            self.marcador.animate.move_to(destino),
            FadeOut(self.etiqueta_t),
            FadeIn(nueva_etiqueta),
            run_time=1.0,
        )
        self.remove(self.etiqueta_t)
        self.etiqueta_t = nueva_etiqueta
        self.add(self.etiqueta_t)

        salida = self.comparar(t)
        color = COLOR_DE[salida]
        self.marcador.set_color(color)
        self.etiqueta_t.set_color(color)
        self.panel.ir_a(self, {"-": L_RET_MENOR, "=": L_RET_IGUAL, "+": L_RET_MAYOR}[salida])
        self.terminal.escribir_salida(self, salida, color=color)

        assert salida == esperado, f"{archivo}: se esperaba {esperado}, salio {salida}"
        tilde = tilde_ok()
        tilde.next_to(self.terminal.texto_out, RIGHT, buff=0.6)
        self.play(FadeIn(tilde, scale=1.5), Flash(tilde, color=POSITIVO), run_time=0.7)
        self.wait(1.0)

        self.play(FadeOut(rotulo), FadeOut(tilde), run_time=0.4)
        self.marcador.set_color(ACENTO)

    def comparar(self, t: int) -> str:
        """Anima la comparacion `t` vs `MITAD` sobre la linea de tiempo."""
        x_t = self.linea.punto_de(t)
        x_mitad = self.linea.punto_de(MITAD)

        if t == MITAD:
            self.panel.ir_a(self, L_IF_MENOR)
            self.panel.ir_a(self, L_IF_IGUAL)
            self.play(Circumscribe(self.linea.marca_mitad, color=DESTACADO), run_time=0.9)
            return "="

        self.panel.ir_a(self, L_IF_MENOR)
        if t > MITAD:
            self.panel.ir_a(self, L_IF_IGUAL)
        flecha = Arrow(
            start=x_t + UP * 0.98,
            end=x_mitad + UP * 0.98,
            buff=0.05,
            stroke_width=4,
            color=ACENTO if t < MITAD else NEGATIVO,
            max_tip_length_to_length_ratio=0.25,
        )
        falta = abs(MITAD - t)
        texto = Text(
            f"{'faltan' if t < MITAD else 'sobran'} {falta} s",
            font=FUENTE_MONO,
            color=ACENTO if t < MITAD else NEGATIVO,
            font_size=20,
        ).next_to(flecha, UP, buff=0.08)
        self.play(Create(flecha), FadeIn(texto), run_time=0.8)
        self.wait(0.5)
        self.play(FadeOut(flecha), FadeOut(texto), run_time=0.4)
        return "-" if t < MITAD else "+"

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("A la mitad", tam=40),
            subtitulo("H:M:S → segundos, y el problema es comparar dos numeros.", tam=28),
            subtitulo("3 casos de ejemplo, 3 aciertos.", tam=26),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.2)
        self.play(FadeIn(cierre[2]), run_time=0.6)
        self.wait(1.6)
        self.play(FadeOut(cierre), run_time=0.8)
