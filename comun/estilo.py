"""Estilo visual y utilidades compartidas por todas las animaciones del TAP 2026.

La idea es que cada problema sea una instancia del mismo lenguaje visual:

* fondo oscuro y paleta consistente (estilo 3blue1brown),
* un panel de codigo Python a la izquierda con un resaltador que sigue la
  ejecucion linea por linea,
* un panel de variables que se actualiza mientras el codigo avanza,
* una zona de "escenario" a la derecha donde cada problema dibuja su propia
  metafora visual (una linea de tiempo, un arreglo, un grafo, ...).
"""

from __future__ import annotations

import textwrap
from collections.abc import Sequence

from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Code,
    Create,
    FadeIn,
    FadeOut,
    Line,
    ManimColor,
    Mobject,
    Paragraph,
    Rectangle,
    Scene,
    Text,
    VGroup,
    Write,
    config,
)

# --------------------------------------------------------------------------- #
# Paleta
# --------------------------------------------------------------------------- #

FONDO = ManimColor("#0E1116")
TINTA = ManimColor("#E8EAED")
TENUE = ManimColor("#8A94A6")

ACENTO = ManimColor("#3FA9F5")  # azul principal
ACENTO_2 = ManimColor("#2EC4B6")  # verde agua
DESTACADO = ManimColor("#FFC857")  # amarillo (foco de atencion)
POSITIVO = ManimColor("#5FD68B")  # verde (ok / mas)
NEGATIVO = ManimColor("#FF6B6B")  # rojo (no / menos)

FUENTE_TEXTO = "Segoe UI"
FUENTE_MONO = "Consolas"


def configurar() -> None:
    """Configuracion global de Manim comun a todas las escenas."""
    config.background_color = FONDO


# --------------------------------------------------------------------------- #
# Piezas reutilizables
# --------------------------------------------------------------------------- #


def titulo(texto: str, tam: float = 44) -> Text:
    return Text(texto, font=FUENTE_TEXTO, weight="BOLD", color=TINTA, font_size=tam)


def subtitulo(texto: str, tam: float = 26) -> Text:
    return Text(texto, font=FUENTE_TEXTO, color=TENUE, font_size=tam)


def portada(letra: str, nombre: str, idea: str) -> VGroup:
    """Placa de titulo: letra del problema, nombre e idea central en una frase."""
    marco = Rectangle(width=1.5, height=1.5, color=ACENTO, stroke_width=5)
    marco.round_corners(0.25)
    ltr = titulo(letra, tam=72).set_color(ACENTO).move_to(marco)
    insignia = VGroup(marco, ltr)

    nom = titulo(nombre)
    idea_txt = subtitulo(idea, tam=28)

    return VGroup(insignia, nom, idea_txt).arrange(DOWN, buff=0.45)


def bloque(
    texto: str, tam: float = 22, ancho_car: int = 92, color=TINTA, fuente: str | None = None
) -> Paragraph:
    """Parrafo justificado a la izquierda, con corte de linea automatico."""
    lineas = textwrap.wrap(" ".join(texto.split()), width=ancho_car) or [" "]
    return Paragraph(
        *lineas,
        font=fuente or FUENTE_TEXTO,
        color=color,
        font_size=tam,
        line_spacing=0.65,
        alignment="left",
    )


def tiempo_de_lectura(texto: str, palabras_por_seg: float = 6.0) -> float:
    """Cuanto dejar una pagina de texto en pantalla.

    Va a ritmo de lectura rapida a proposito: la pagina esta para el que quiera
    leer el enunciado, y para eso siempre puede pausar (por eso la pista al pie).
    """
    return max(4.0, len(texto.split()) / palabras_por_seg)


def tilde_ok() -> VGroup:
    """Un tilde dibujado a mano (no dependemos de que la fuente tenga el glifo)."""
    trazo_corto = Line([-0.18, 0.02, 0], [-0.05, -0.15, 0])
    trazo_largo = Line([-0.05, -0.15, 0], [0.22, 0.22, 0])
    return VGroup(trazo_corto, trazo_largo).set_stroke(POSITIVO, width=6)


def cruz(color=NEGATIVO, tam: float = 0.16, grosor: float = 5) -> VGroup:
    """Una X dibujada a mano, la hermana de `tilde_ok`."""
    a = Line([-tam, -tam, 0], [tam, tam, 0])
    b = Line([-tam, tam, 0], [tam, -tam, 0])
    return VGroup(a, b).set_stroke(color, width=grosor)


class PaginaEnunciado(VGroup):
    """Una pagina de texto: el enunciado tal cual, para quien quiera leerlo.

    `secciones` es una lista de `(encabezado, cuerpo)`; el encabezado puede ser
    None para un parrafo suelto del relato.
    """

    def __init__(
        self,
        cabecera: str,
        secciones: Sequence[tuple[str | None, str]],
        tam: float = 22,
        ancho_car: int = 92,
        alto_max: float = 6.6,
        con_pista: bool = True,
    ):
        super().__init__()
        self.texto_plano = " ".join(cuerpo for _, cuerpo in secciones)

        titulo_mob = Text(
            cabecera, font=FUENTE_TEXTO, weight="BOLD", color=ACENTO, font_size=30
        )
        regla = Line(LEFT * 5.6, RIGHT * 5.6, color=TENUE, stroke_width=1.5)

        partes = VGroup()
        for encabezado, cuerpo in secciones:
            if encabezado:
                partes.add(
                    Text(
                        encabezado,
                        font=FUENTE_TEXTO,
                        weight="BOLD",
                        color=ACENTO_2,
                        font_size=tam + 2,
                    )
                )
            partes.add(bloque(cuerpo, tam=tam, ancho_car=ancho_car))
        partes.arrange(DOWN, aligned_edge=LEFT, buff=0.3)

        cuerpo_grupo = VGroup(titulo_mob, regla, partes).arrange(DOWN, buff=0.3)
        titulo_mob.align_to(partes, LEFT)
        regla.align_to(partes, LEFT)
        if cuerpo_grupo.height > alto_max:
            cuerpo_grupo.scale_to_fit_height(alto_max)
        self.add(cuerpo_grupo)
        self.cuerpo = cuerpo_grupo

        self.pista = Text(
            "podes pausar para leerlo con calma",
            font=FUENTE_TEXTO,
            color=TENUE,
            font_size=18,
        )
        self.pista.next_to(cuerpo_grupo, DOWN, buff=0.45).align_to(cuerpo_grupo, LEFT)
        if con_pista:
            self.add(self.pista)

    def mostrar(self, escena: Scene, espera: float | None = None) -> None:
        escena.play(FadeIn(self, shift=UP * 0.2), run_time=0.9)
        escena.wait(espera if espera is not None else tiempo_de_lectura(self.texto_plano))
        escena.play(FadeOut(self), run_time=0.6)


class TablaEjemplos(VGroup):
    """Los casos de ejemplo del enunciado: entrada -> salida."""

    def __init__(self, casos: Sequence[tuple[str, str]], tam: float = 24):
        super().__init__()
        cab_in = Text("entrada", font=FUENTE_TEXTO, color=TENUE, font_size=tam - 4)
        cab_out = Text("salida", font=FUENTE_TEXTO, color=TENUE, font_size=tam - 4)
        filas = [(cab_in, cab_out)]
        for entrada, salida in casos:
            filas.append(
                (
                    Text(entrada, font=FUENTE_MONO, color=TINTA, font_size=tam),
                    Text(salida, font=FUENTE_MONO, color=DESTACADO, font_size=tam),
                )
            )

        col_in = VGroup(*[f[0] for f in filas]).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        col_out = VGroup(*[f[1] for f in filas]).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        col_out.next_to(col_in, RIGHT, buff=1.6)
        for izq, der in filas:
            der.match_y(izq)
        self.add(col_in, col_out)


class PanelCodigo(VGroup):
    """Panel de codigo con un resaltador que marca la linea en ejecucion."""

    def __init__(self, fuente: str, ancho: float = 6.4, tam_fuente: float = 17):
        super().__init__()
        self.codigo = Code(
            code_string=fuente,
            language="python",
            formatter_style="one-dark",
            background="window",
            background_config={
                "stroke_color": TENUE,
                "fill_color": ManimColor("#141922"),
                "stroke_width": 1.5,
            },
            paragraph_config={"font": FUENTE_MONO, "font_size": tam_fuente},
        )
        if self.codigo.width > ancho:
            self.codigo.scale_to_fit_width(ancho)

        # Alto del resaltador = el paso real entre lineas. No sirve
        # `primera.height + margen`: la altura de una linea depende de si tiene
        # descendentes, y un margen fijo no acompania al `scale_to_fit_width`
        # de arriba, asi que en un panel de 23 lineas el resaltador tapaba dos.
        # Mediana de los pasos, para que una linea en blanco no lo desvie.
        lineas = self.codigo.code_lines
        pasos = sorted(
            abs(a.get_center()[1] - b.get_center()[1])
            for a, b in zip(lineas, lineas[1:])
        )
        pasos = [p for p in pasos if p > 1e-6]
        alto = pasos[len(pasos) // 2] * 1.02 if pasos else lineas[0].height * 1.6

        self.opacidad_resaltado = 0.20
        self.resaltador = Rectangle(
            width=self.codigo.width * 0.94,
            height=alto,
            stroke_width=0,
            fill_color=DESTACADO,
            fill_opacity=0,
        )
        self.resaltador.move_to(self.codigo)
        self.add(self.codigo, self.resaltador)
        self.linea_actual: int | None = None

    def _centro_de(self, n: int):
        linea = self.codigo.code_lines[n]
        return [self.codigo.get_center()[0], linea.get_center()[1], 0]

    def aparecer(self, escena: Scene, tiempo: float = 1.0) -> None:
        escena.play(FadeIn(self.codigo, shift=RIGHT * 0.3), run_time=tiempo)

    def ir_a(self, escena: Scene, n: int, tiempo: float = 0.45) -> None:
        """Mueve el resaltador a la linea `n` (0-indexada) y lo deja ahi."""
        destino = self._centro_de(n)
        if self.linea_actual is None:
            self.resaltador.move_to(destino)
            escena.play(
                self.resaltador.animate.set_fill(
                    DESTACADO, opacity=self.opacidad_resaltado
                ),
                run_time=tiempo,
            )
        else:
            escena.play(self.resaltador.animate.move_to(destino), run_time=tiempo)
        self.linea_actual = n

    def apagar(self, escena: Scene, tiempo: float = 0.3) -> None:
        escena.play(self.resaltador.animate.set_fill(opacity=0), run_time=tiempo)
        self.linea_actual = None


class PanelVariables(VGroup):
    """Tabla `nombre = valor` que se actualiza durante la traza."""

    def __init__(self, nombres: Sequence[str], tam: float = 24):
        super().__init__()
        self.tam = tam
        self.filas: dict[str, VGroup] = {}
        filas = VGroup()
        for nombre in nombres:
            etiqueta = Text(nombre, font=FUENTE_MONO, color=TENUE, font_size=tam)
            igual = Text("=", font=FUENTE_MONO, color=TENUE, font_size=tam)
            valor = Text("-", font=FUENTE_MONO, color=TINTA, font_size=tam)
            igual.next_to(etiqueta, RIGHT, buff=0.2)
            valor.next_to(igual, RIGHT, buff=0.2)
            fila = VGroup(etiqueta, igual, valor)
            self.filas[nombre] = fila
            filas.add(fila)
        filas.arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        self.add(filas)
        self.filas_grupo = filas

    def asignar_muchas(
        self, escena: Scene, pares: Sequence[tuple[str, object, ManimColor]],
        tiempo: float = 0.32,
    ) -> None:
        """Como `asignar`, pero varias variables en un solo `play`."""
        anims = []
        cambios = []
        for nombre, valor, color in pares:
            fila = self.filas[nombre]
            viejo = fila[2]
            nuevo = Text(str(valor), font=FUENTE_MONO, color=color, font_size=self.tam)
            nuevo.next_to(fila[1], RIGHT, buff=0.2)
            anims += [FadeOut(viejo, shift=UP * 0.15), FadeIn(nuevo, shift=UP * 0.15)]
            cambios.append((fila, viejo, nuevo))
        escena.play(*anims, run_time=tiempo)
        for fila, viejo, nuevo in cambios:
            fila.remove(viejo)
            fila.add(nuevo)

    def valor_mob(self, nombre: str) -> Text:
        return self.filas[nombre][2]

    def asignar(
        self, escena: Scene, nombre: str, valor, color=DESTACADO, tiempo: float = 0.5
    ) -> None:
        fila = self.filas[nombre]
        viejo = fila[2]
        nuevo = Text(str(valor), font=FUENTE_MONO, color=color, font_size=self.tam)
        nuevo.next_to(fila[1], RIGHT, buff=0.2)
        escena.play(
            FadeOut(viejo, shift=UP * 0.15),
            FadeIn(nuevo, shift=UP * 0.15),
            run_time=tiempo,
        )
        fila.remove(viejo)
        fila.add(nuevo)


class Terminal(VGroup):
    """Cajita que muestra la entrada estandar y la salida producida."""

    def __init__(self, ancho: float = 4.8, alto: float = 1.9):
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
        self.rotulo_in = subtitulo("entrada", tam=18)
        self.rotulo_out = subtitulo("salida", tam=18)
        self.rotulo_in.move_to(self.marco.get_left() + RIGHT * 0.85 + UP * 0.42)
        self.rotulo_out.move_to(self.marco.get_left() + RIGHT * 0.78 + DOWN * 0.42)
        self.texto_in = self._hueco(self.rotulo_in)
        self.texto_out = self._hueco(self.rotulo_out)
        # Todo entra al VGroup para que mover la terminal mueva sus partes.
        self.add(self.marco, self.rotulo_in, self.rotulo_out, self.texto_in, self.texto_out)

    def _hueco(self, ancla: Text) -> Text:
        hueco = Text(" ", font=FUENTE_MONO, color=TINTA, font_size=26)
        hueco.next_to(ancla, RIGHT, buff=0.35)
        return hueco

    def mostrar_marco(self, escena: Scene) -> None:
        escena.play(
            Create(self.marco),
            Write(self.rotulo_in),
            Write(self.rotulo_out),
            run_time=0.8,
        )

    def escribir_entrada(self, escena: Scene, texto: str, tiempo: float = 0.6) -> Text:
        nuevo = Text(texto, font=FUENTE_MONO, color=ACENTO, font_size=26)
        nuevo.next_to(self.rotulo_in, RIGHT, buff=0.35)
        escena.play(FadeOut(self.texto_in), FadeIn(nuevo), run_time=tiempo)
        self.remove(self.texto_in)
        self.texto_in = nuevo
        self.add(nuevo)
        return nuevo

    def escribir_salida(
        self, escena: Scene, texto: str, color=POSITIVO, tiempo: float = 0.6
    ) -> Text:
        nuevo = Text(texto, font=FUENTE_MONO, color=color, font_size=32, weight="BOLD")
        nuevo.next_to(self.rotulo_out, RIGHT, buff=0.35)
        escena.play(FadeOut(self.texto_out), FadeIn(nuevo, scale=1.4), run_time=tiempo)
        self.remove(self.texto_out)
        self.texto_out = nuevo
        self.add(nuevo)
        return nuevo

    def limpiar(self, escena: Scene, tiempo: float = 0.3) -> None:
        escena.play(FadeOut(self.texto_in), FadeOut(self.texto_out), run_time=tiempo)
        self.remove(self.texto_in, self.texto_out)
        self.texto_in = self._hueco(self.rotulo_in)
        self.texto_out = self._hueco(self.rotulo_out)
        self.add(self.texto_in, self.texto_out)


def desvanecer_todo(escena: Scene, *excepto: Mobject, tiempo: float = 0.8) -> None:
    """Saca de escena todo lo que no este en `excepto`."""
    conservar = set(excepto)
    salen = [m for m in escena.mobjects if m not in conservar]
    if salen:
        escena.play(*[FadeOut(m) for m in salen], run_time=tiempo)


__all__ = [
    "ACENTO",
    "ACENTO_2",
    "DESTACADO",
    "FONDO",
    "FUENTE_MONO",
    "FUENTE_TEXTO",
    "LEFT",
    "NEGATIVO",
    "POSITIVO",
    "PaginaEnunciado",
    "PanelCodigo",
    "PanelVariables",
    "TENUE",
    "TINTA",
    "TablaEjemplos",
    "Terminal",
    "bloque",
    "configurar",
    "desvanecer_todo",
    "portada",
    "subtitulo",
    "tiempo_de_lectura",
    "titulo",
]
