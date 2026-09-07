"""Animacion del Problema B - "Bitacora rosarina" (TAP 2026).

Render:
    uv run manim render -qh B/animacion.py ProblemaB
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

VOCALES = set("AEIOU")

CODIGO = """VOCALES = set("AEIOU")

def resolver(s):
    candidatos = set()
    for i in range(len(s) - 4):
        v = s[i:i+5]
        if (v[0] == v[4] and v[0] in VOCALES
                and v[1:4] == "GAS"):
            candidatos.add(s[:i+1] + s[i+5:])
    if not candidatos:
        return "-"
    if len(candidatos) > 1:
        return "+"
    return candidatos.pop()

s = input().strip()
print(resolver(s))"""

# Indices (0-based) de las lineas del panel de codigo.
L_VOCALES = 0
L_FOR = 4
L_VENTANA = 5
L_IF = 6
L_ADD = 8
L_IF_VACIO = 9
L_RET_MENOS = 10
L_IF_MAS = 11
L_RET_MAS = 12
L_RET_POP = 13
L_LEER = 15
L_IMPRIMIR = 16

CASOS = [
    ("B1.in", "ROSARIGASINO", "ROSARINO"),
    ("B2.in", "PRALINE", "-"),
    ("B3.in", "AGASAJOGASO", "+"),
    ("B4.in", "TAGASAP", "TAP"),
    ("B5.in", "ENTREGASEGASEMOS", "ENTREGASEMOS"),
]

# Enunciado tal cual aparece en el cuaderno de problemas, para quien quiera
# leerlo antes de que empecemos a explicarlo.
ENUNCIADO = [
    (
        None,
        "Camila esta de paseo por primera vez en Rosario. Mientras caminaba "
        "por sus calles, escuchaba palabras que no entendia, asi que decidio "
        "escribirlas en su bitacora.",
    ),
    (
        None,
        "Al llegar al cuarto de su hotel, decidio descifrar este misterioso "
        "codigo. Luego de pasar horas analizando las palabras, cree haberlo "
        "descubierto: los rosarinos toman una palabra, duplican una de sus "
        "vocales (A, E, I, O, U) y luego agregan la palabra GAS entre ambas "
        "vocales. Por ejemplo: ROSARINO -> ROSARIINO -> ROSARIGASINO.",
    ),
    (
        None,
        "Ahora quiere tomar su lista y traducirla eliminando esta "
        "transformacion. Sin embargo, noto que tenia palabras que parecian no "
        "seguir esta regla, como PRALINE y ENTRECOT. Tambien encontro "
        "palabras que podrian tener mas de una posible traduccion, como "
        "AGASAJOGASO, que podria provenir de AGASAJO o de AJOGASO.",
    ),
    (
        None,
        "Camila quiere que le escribamos un programa que la ayude en esta "
        "tediosa tarea.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "Una linea con una palabra de la lista de Camila: una cadena no "
        "vacia de letras mayusculas de la A a la Z, de longitud menor o "
        "igual a 100.",
    ),
    (
        "Salida",
        "La palabra descifrada, si hay una sola forma de hacerlo. El "
        "caracter '+' si hay mas de una respuesta posible. El caracter '-' "
        "si no hay ninguna.",
    ),
]

EJEMPLOS_ENUNCIADO = [
    ("ROSARIGASINO", "ROSARINO"),
    ("PRALINE", "-"),
    ("AGASAJOGASO", "+"),
    ("TAGASAP", "TAP"),
    ("ENTREGASEGASEMOS", "ENTREGASEMOS"),
]


def tilde_ok() -> VGroup:
    """Un tilde dibujado a mano (no dependemos de que la fuente tenga el glifo)."""
    trazo_corto = Line([-0.18, 0.02, 0], [-0.05, -0.15, 0])
    trazo_largo = Line([-0.05, -0.15, 0], [0.22, 0.22, 0])
    return VGroup(trazo_corto, trazo_largo).set_stroke(POSITIVO, width=6)


def cruz_no() -> VGroup:
    """Una cruz dibujada a mano, para marcar una ventana que no encaja."""
    a = Line([-0.14, -0.14, 0], [0.14, 0.14, 0])
    b = Line([-0.14, 0.14, 0], [0.14, -0.14, 0])
    return VGroup(a, b).set_stroke(NEGATIVO, width=5)


class Cinta(VGroup):
    """Fila de casilleros con las letras de una palabra, y una ventana de 5
    celdas que se desliza sobre ella para buscar el patron vocal-GAS-vocal."""

    def __init__(self, palabra: str, ancho_max: float = 6.6):
        super().__init__()
        self.palabra = palabra
        n = len(palabra)
        buff = 0.05
        ancho_celda = min(0.62, (ancho_max - (n - 1) * buff) / n)
        tam_letra = max(14, min(26, ancho_celda * 42))

        self.celdas = VGroup()
        self.letras = VGroup()
        for c in palabra:
            celda = Rectangle(
                width=ancho_celda,
                height=ancho_celda + 0.15,
                stroke_color=TENUE,
                stroke_width=1.5,
                fill_opacity=0,
            )
            letra = Text(c, font=FUENTE_MONO, color=TINTA, font_size=tam_letra)
            self.celdas.add(celda)
            self.letras.add(letra)
        self.celdas.arrange(RIGHT, buff=buff)
        for celda, letra in zip(self.celdas, self.letras):
            letra.move_to(celda)

        self.ventana = Rectangle(
            width=ancho_celda * 5 + buff * 4 + 0.06,
            height=ancho_celda + 0.32,
            stroke_color=DESTACADO,
            stroke_width=3,
            fill_color=DESTACADO,
            fill_opacity=0.12,
        )
        self.ventana.move_to(VGroup(self.celdas[0], self.celdas[4]))
        self.add(self.celdas, self.letras, self.ventana)

    def punto_de(self, i: int):
        return VGroup(self.celdas[i], self.celdas[i + 4]).get_center()

    def mover_ventana(self, escena: Scene, i: int, tiempo: float = 0.3) -> None:
        escena.play(self.ventana.animate.move_to(self.punto_de(i)), run_time=tiempo)

    def marcar(self, i: int, color, opacidad: float = 0.3):
        return [
            self.celdas[j].animate.set_fill(color, opacity=opacidad)
            for j in range(i, i + 5)
        ]

    def limpiar(self, i: int):
        return [self.celdas[j].animate.set_fill(opacity=0) for j in range(i, i + 5)]


class ProblemaB(Scene):
    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.armar_tablero()
        for indice, (archivo, palabra, esperado) in enumerate(CASOS):
            self.correr_caso(archivo, palabra, esperado, detallado=indice < 3)
        self.cerrar()

    # ------------------------------------------------------------------ #

    def presentar(self) -> None:
        placa = portada(
            "B",
            "Bitacora rosarina",
            "una ventana de 5 letras que recorre la palabra",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=0.9)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema B - Bitacora rosarina", ENUNCIADO)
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
            "La codificacion mete una vocal, GAS, y la misma vocal de nuevo.",
            tam=28,
        ).to_edge(UP, buff=0.9)
        self.play(Write(enunciado), run_time=1.2)

        palabra_demo = "AGASAJOGASO"
        cinta = Cinta(palabra_demo, ancho_max=8.5).move_to(UP * 1.4)
        self.play(FadeIn(cinta.celdas), FadeIn(cinta.letras), run_time=0.8)
        self.play(FadeIn(cinta.ventana), run_time=0.3)
        self.wait(0.3)

        pista = subtitulo(
            "Buscamos una ventana de 5: vocal, G, A, S, la misma vocal.", tam=24
        ).next_to(cinta, DOWN, buff=0.55)
        self.play(FadeIn(pista, shift=UP * 0.15), run_time=0.7)

        # Primera ventana que encaja: da AJOGASO.
        cinta.mover_ventana(self, 0, tiempo=0.6)
        self.play(*cinta.marcar(0, POSITIVO), run_time=0.5)
        cand1 = Text(
            "-> AJOGASO", font=FUENTE_MONO, color=DESTACADO, font_size=26
        ).next_to(pista, DOWN, buff=0.4)
        self.play(FadeIn(cand1, shift=UP * 0.15), run_time=0.6)
        self.wait(0.7)
        self.play(*cinta.limpiar(0), run_time=0.3)

        # Segunda ventana que tambien encaja, en otro lugar: da AGASAJO.
        cinta.mover_ventana(self, 6, tiempo=0.7)
        self.play(*cinta.marcar(6, POSITIVO), run_time=0.5)
        cand2 = Text(
            "-> AGASAJO", font=FUENTE_MONO, color=DESTACADO, font_size=26
        ).next_to(cand1, DOWN, buff=0.25)
        self.play(FadeIn(cand2, shift=UP * 0.15), run_time=0.6)
        self.wait(0.7)

        moraleja = subtitulo(
            "Dos ventanas, dos palabras distintas: la respuesta es ambigua.",
            tam=26,
        ).next_to(cand2, DOWN, buff=0.45)
        self.play(FadeIn(moraleja, shift=UP * 0.2), run_time=0.8)
        self.wait(1.6)

        desvanecer_todo(self)

        # Segundo matiz: dos ventanas pueden coincidir en la MISMA palabra.
        enunciado2 = subtitulo(
            "A veces dos ventanas distintas dan la misma palabra: no cuenta doble.",
            tam=27,
        ).to_edge(UP, buff=0.9)
        self.play(Write(enunciado2), run_time=1.1)

        candidatos_ej = VGroup(
            Text("ventana en i=4  -> ENTREGASEMOS", font=FUENTE_MONO, color=ACENTO, font_size=26),
            Text("ventana en i=8  -> ENTREGASEMOS", font=FUENTE_MONO, color=ACENTO, font_size=26),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        candidatos_ej.next_to(enunciado2, DOWN, buff=0.8)
        self.play(FadeIn(candidatos_ej[0], shift=UP * 0.15), run_time=0.8)
        self.wait(0.4)
        self.play(FadeIn(candidatos_ej[1], shift=UP * 0.15), run_time=0.8)
        self.wait(0.5)

        conjunto = Text(
            'set(...) = {"ENTREGASEMOS"}   -> una sola respuesta',
            font=FUENTE_MONO,
            color=POSITIVO,
            font_size=28,
        ).next_to(candidatos_ej, DOWN, buff=0.6)
        self.play(FadeIn(conjunto, shift=UP * 0.2), run_time=0.9)
        self.wait(1.4)

        desvanecer_todo(self)

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.3, tam_fuente=17)
        self.panel.to_edge(LEFT, buff=0.5)
        self.panel.shift(UP * 0.15)
        self.panel.aparecer(self)

        self.vars = PanelVariables(["s", "salida"], tam=24)
        self.vars.move_to([3.6, -1.2, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.7)

        self.terminal = Terminal(ancho=5.6, alto=1.8)
        self.terminal.move_to([3.6, -2.9, 0])
        self.terminal.mostrar_marco(self)
        self.wait(0.3)

    # ------------------------------------------------------------------ #

    def correr_caso(
        self, archivo: str, palabra: str, esperado: str, detallado: bool = True
    ) -> None:
        rotulo = subtitulo(f"caso {archivo}", tam=24).move_to([3.6, 3.35, 0])
        self.play(FadeIn(rotulo, shift=DOWN * 0.15), run_time=0.5)

        self.terminal.limpiar(self)
        self.terminal.escribir_entrada(self, palabra)
        self.panel.ir_a(self, L_LEER)
        self.vars.asignar(self, "s", palabra, color=ACENTO, tiempo=0.35)

        cinta = Cinta(palabra, ancho_max=6.6).move_to([3.6, 1.1, 0])
        self.play(FadeIn(cinta.celdas), FadeIn(cinta.letras), run_time=0.5)
        self.play(FadeIn(cinta.ventana), run_time=0.25)

        self.panel.ir_a(self, L_FOR)

        n = len(palabra)
        vistos: set[str] = set()
        chips = VGroup().next_to(cinta, DOWN, buff=0.5)
        self.add(chips)
        tiempo_paso = 0.28 if detallado else 0.12
        tiempo_if = 0.18 if detallado else 0.08

        for i in range(n - 4):
            cinta.mover_ventana(self, i, tiempo=tiempo_paso)
            self.panel.ir_a(self, L_VENTANA, tiempo=tiempo_if)
            ventana = palabra[i : i + 5]
            self.panel.ir_a(self, L_IF, tiempo=tiempo_if)
            encaja = (
                ventana[0] == ventana[4]
                and ventana[0] in VOCALES
                and ventana[1:4] == "GAS"
            )
            if encaja:
                self.play(*cinta.marcar(i, POSITIVO), run_time=0.4)
                self.panel.ir_a(self, L_ADD, tiempo=0.3)
                candidato = palabra[: i + 1] + palabra[i + 5 :]
                if candidato not in vistos:
                    vistos.add(candidato)
                    chip = Text(
                        candidato, font=FUENTE_MONO, color=DESTACADO, font_size=22
                    )
                    chips.add(chip)
                    chips.arrange(DOWN, buff=0.15).next_to(cinta, DOWN, buff=0.5)
                    self.play(FadeIn(chip, shift=UP * 0.15), run_time=0.5)
                else:
                    marca = Text("(repetido)", font=FUENTE_MONO, color=TENUE, font_size=18)
                    marca.next_to(chips, DOWN, buff=0.15)
                    self.play(FadeIn(marca, shift=UP * 0.1), run_time=0.35)
                    self.wait(0.15)
                    self.play(FadeOut(marca), run_time=0.2)
                self.wait(0.3 if detallado else 0.05)
                self.play(*cinta.limpiar(i), run_time=0.25)
            elif detallado:
                equis = cruz_no().move_to(cinta.ventana.get_top() + UP * 0.3)
                self.play(FadeIn(equis, scale=1.3), run_time=0.18)
                self.play(FadeOut(equis), run_time=0.12)

        self.panel.ir_a(self, L_IF_VACIO)
        if not vistos:
            self.panel.ir_a(self, L_RET_MENOS)
            salida = "-"
        elif len(vistos) > 1:
            self.panel.ir_a(self, L_IF_MAS)
            self.panel.ir_a(self, L_RET_MAS)
            salida = "+"
        else:
            self.panel.ir_a(self, L_IF_MAS)
            self.panel.ir_a(self, L_RET_POP)
            salida = next(iter(vistos))

        self.panel.ir_a(self, L_IMPRIMIR, tiempo=0.35)
        color = POSITIVO if salida not in ("-", "+") else (NEGATIVO if salida == "-" else DESTACADO)
        self.terminal.escribir_salida(self, salida, color=color)
        self.vars.asignar(self, "salida", salida, color=color, tiempo=0.5)

        assert salida == esperado, f"{archivo}: se esperaba {esperado}, salio {salida}"
        tilde = tilde_ok()
        tilde.next_to(self.terminal.texto_out, RIGHT, buff=0.6)
        self.play(FadeIn(tilde, scale=1.5), Flash(tilde, color=POSITIVO), run_time=0.6)
        self.wait(0.8 if detallado else 0.4)

        self.play(
            FadeOut(rotulo), FadeOut(tilde), FadeOut(cinta), FadeOut(chips), run_time=0.4
        )

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("Bitacora rosarina", tam=40),
            subtitulo("Una ventana de 5 letras, un patron, y un set para no repetir.", tam=28),
            subtitulo("5 casos de ejemplo, 5 aciertos.", tam=26),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.2)
        self.play(FadeIn(cierre[2]), run_time=0.6)
        self.wait(1.6)
        self.play(FadeOut(cierre), run_time=0.8)
