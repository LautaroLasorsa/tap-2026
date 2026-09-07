"""Animacion del Problema M - "Mendocinos maniobrando malbec" (TAP 2026).

Render:
    uv run manim render -qh M/animacion.py ProblemaM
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
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    Flash,
    Line,
    ManimColor,
    Paragraph,
    Rectangle,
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
    Terminal,
    configurar,
    desvanecer_todo,
    portada,
    subtitulo,
    tiempo_de_lectura,
    titulo,
)

configurar()

# Color local: el malbec. No esta en la paleta comun porque es propio de M.
VINO = ManimColor("#C2456B")
VINO_CLARO = ManimColor("#F4A0B8")
FONDO_NODO = ManimColor("#141922")

# --------------------------------------------------------------------------- #
# El codigo que se muestra en pantalla (recorte de M/solucion.py)
# --------------------------------------------------------------------------- #

CODIGO = """def llenar(i, l, r, b, resto):   # deposita en [0..b]
    if r <= b:                   # el bloque entra entero
        c = min(cap[i] - total(i), resto)
        aplicar(i, mas=c)        # O(1): marca perezosa
        return resto - c
    if l > b:
        return resto
    bajar(i)
    m = (l + r) // 2
    resto = llenar(2*i+1, m+1, r, b, resto)
    return llenar(2*i, l, m, b, resto)

def tomar(i, l, r, lq, rq):      # se lleva [lq..rq]
    if lq <= l and r <= rq:
        cuanto = total(i)
        aplicar(i, vaciar=True)  # O(1): marca perezosa
        return cuanto
    if r < lq or rq < l:
        return 0
    bajar(i)
    m = (l + r) // 2
    return (tomar(2*i, l, m, lq, rq) +
            tomar(2*i+1, m+1, r, lq, rq))"""

# Indices (0-based) de las lineas del panel de codigo.
L_LLENAR_DEF = 0
L_LLENAR_ENTERO = 1
L_LLENAR_C = 2
L_LLENAR_APLICAR = 3
L_LLENAR_RET = 4
L_LLENAR_BAJAR = 7
L_LLENAR_DER = 9
L_LLENAR_IZQ = 10
L_TOMAR_DEF = 12
L_TOMAR_ENTERO = 13
L_TOMAR_CUANTO = 14
L_TOMAR_VACIAR = 15
L_TOMAR_RET = 16
L_TOMAR_BAJAR = 19

# --------------------------------------------------------------------------- #
# El unico caso de prueba de la carpeta: M1.in
# --------------------------------------------------------------------------- #

CAPACIDADES = [3, 15, 2, 10, 6]

# (tipo, a, b, estado resultante, extra)
#   tipo 1 -> extra = litros que se perdieron en el piso
#   tipo 2 -> extra = litros que se lleva el enologo
DIAS = [
    (1, 4, 7, [0, 0, 0, 7, 0], 0),
    (1, 5, 10, [0, 0, 1, 10, 6], 0),
    (2, 3, 4, [0, 0, 0, 0, 6], 11),
    (2, 1, 5, [0, 0, 0, 0, 0], 6),
    (1, 1, 5, [3, 0, 0, 0, 0], 2),
    (1, 2, 12, [3, 12, 0, 0, 0], 0),
    (2, 1, 2, [0, 0, 0, 0, 0], 15),
]
SALIDA_ESPERADA = [11, 6, 15]

# Ejemplo didactico de la seccion de la idea: 8 barriles, sin piso a la vista.
CAPS_IDEA = [3, 5, 2, 4, 6, 3, 4, 2]

# --------------------------------------------------------------------------- #
# El enunciado, tal cual, para quien quiera leerlo antes de la explicacion
# --------------------------------------------------------------------------- #

ENUNCIADO = [
    (
        None,
        "En una montaña de Mendoza hay N barriles de malbec dispuestos en una hilera, "
        "numerados del 1 al N desde la base de la montaña hasta la cumbre. Cada barril "
        "tiene una capacidad fija. Al comienzo de una temporada vinicultora, todos los "
        "barriles están vacíos.",
    ),
    (
        None,
        "La temporada dura M días. En cada uno de ellos ocurre exactamente una de las "
        "siguientes operaciones:",
    ),
    (
        "El vinicultor deposita",
        "Deposita V litros de malbec en el B-ésimo barril. Si al agregar el malbec la "
        "cantidad almacenada supera la capacidad del barril, el excedente fluye hacia el "
        "barril B-1. Si este también supera su capacidad, el excedente continúa hacia el "
        "barril B-2, y así sucesivamente. Si el barril 1 también se desborda, el "
        "excedente cae al piso y se pierde.",
    ),
    (
        "El enólogo toma",
        "Toma todo el malbec de todos los barriles entre el L-ésimo barril y el R-ésimo "
        "barril, inclusive. Luego de esta operación, todos esos barriles quedan vacíos.",
    ),
    (
        None,
        "Para cada operación en la que un enólogo toma malbec, tenés que decir cuántos "
        "litros obtuvo.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "La primera línea contiene dos enteros N y M (1 <= N, M <= 2·10^5): la cantidad "
        "de barriles y la cantidad de días. La segunda línea contiene N enteros A1..AN "
        "(1 <= Ai <= 10^9), la capacidad de cada barril. Cada una de las M líneas "
        "siguientes describe una operación: «1 B V» (1 <= B <= N, 1 <= V <= 10^9) o "
        "bien «2 L R» (1 <= L <= R <= N).",
    ),
    (
        "Salida",
        "Por cada operación del segundo tipo, una línea con un entero: la cantidad de "
        "litros de malbec que tomó el enólogo.",
    ),
]

EJEMPLO_ENTRADA = [
    "5 7",
    "3 15 2 10 6",
    "1 4 7",
    "1 5 10",
    "2 3 4",
    "2 1 5",
    "1 1 5",
    "1 2 12",
    "2 1 2",
]
EJEMPLO_SALIDA = ["11", "6", "15"]


# --------------------------------------------------------------------------- #
# Helpers visuales locales
# --------------------------------------------------------------------------- #


def tilde_ok() -> VGroup:
    """Un tilde dibujado a mano (no dependemos de que la fuente tenga el glifo)."""
    trazo_corto = Line([-0.18, 0.02, 0], [-0.05, -0.15, 0])
    trazo_largo = Line([-0.05, -0.15, 0], [0.22, 0.22, 0])
    return VGroup(trazo_corto, trazo_largo).set_stroke(POSITIVO, width=6)


def pastilla(texto: str, color=DESTACADO, tam: float = 17) -> VGroup:
    """Etiqueta chiquita con marco redondeado: sirve de 'marca perezosa'."""
    letra = Text(texto, font=FUENTE_MONO, color=color, font_size=tam)
    marco = Rectangle(
        width=letra.width + 0.22,
        height=letra.height + 0.16,
        stroke_color=color,
        stroke_width=2,
        fill_color=FONDO_NODO,
        fill_opacity=1.0,
    )
    marco.round_corners(0.08)
    letra.move_to(marco)
    return VGroup(marco, letra)


class HileraBarriles(VGroup):
    """La hilera de barriles sobre la ladera: la metafora central del problema.

    La altura de cada caja es proporcional a su capacidad, el relleno de vino a
    lo que tiene adentro. Arriba de cada barril van los litros, abajo el numero
    de barril y su capacidad. A la izquierda, el piso (el sumidero).
    """

    def __init__(
        self,
        capacidades,
        ancho: float = 0.66,
        alto_max: float = 1.7,
        sep: float = 0.30,
        tam: float = 18,
        con_piso: bool = True,
        con_ladera: bool = True,
    ):
        super().__init__()
        self.capacidades = list(capacidades)
        self.contenido = [0] * len(self.capacidades)
        self.alto_max = alto_max
        self.tam = tam
        self.ancho_caja = ancho

        cap_max = max(self.capacidades)
        paso = ancho + sep
        n = len(self.capacidades)
        x_ini = -(n - 1) * paso / 2

        self.off_contenido = alto_max + 0.34
        self.off_indice = -0.30
        self.off_cap = -0.64

        self.suelo = Line(
            [x_ini - paso * 1.55, 0, 0],
            [x_ini + (n - 1) * paso + ancho / 2 + 0.2, 0, 0],
            color=TENUE,
            stroke_width=2.5,
        )
        self.add(self.suelo)

        if con_ladera:
            self.ladera = DashedLine(
                [x_ini - paso * 1.5, -0.05, 0],
                [x_ini + (n - 1) * paso + 0.5, alto_max + 0.45, 0],
                color=TENUE,
                stroke_width=2,
                dash_length=0.12,
            ).set_opacity(0.45)
            self.add(self.ladera)
        else:
            self.ladera = VGroup()

        self.cajas = VGroup()
        self.rellenos = VGroup()
        self.rotulos = VGroup()
        self.contenidos_txt = VGroup()
        for j, capacidad in enumerate(self.capacidades):
            alto = 0.42 + (alto_max - 0.42) * capacidad / cap_max
            x = x_ini + j * paso
            caja = Rectangle(
                width=ancho, height=alto, stroke_color=TENUE, stroke_width=2.5
            )
            caja.move_to([x, alto / 2, 0])
            self.cajas.add(caja)

            relleno = Rectangle(
                width=ancho - 0.09,
                height=0.02,
                stroke_width=0,
                fill_color=VINO,
                fill_opacity=0.0,
            )
            relleno.move_to([x, 0.01, 0])
            self.rellenos.add(relleno)

            self.contenidos_txt.add(
                Text("0", font=FUENTE_MONO, color=TENUE, font_size=tam).move_to(
                    [x, self.off_contenido, 0]
                )
            )
            self.rotulos.add(
                Text(
                    str(j + 1), font=FUENTE_MONO, color=TINTA, font_size=tam
                ).move_to([x, self.off_indice, 0]),
                Text(
                    str(capacidad), font=FUENTE_MONO, color=TENUE, font_size=tam - 4
                ).move_to([x, self.off_cap, 0]),
            )
        self.add(self.rellenos, self.cajas, self.rotulos, self.contenidos_txt)

        if con_piso:
            x_piso = x_ini - paso * 1.05
            reja = VGroup(
                *[
                    Line([x_piso - 0.26 + k * 0.13, 0.02, 0], [x_piso - 0.26 + k * 0.13, -0.3, 0])
                    for k in range(5)
                ]
            ).set_stroke(TENUE, width=2.5)
            texto = Text("piso", font=FUENTE_MONO, color=TENUE, font_size=tam - 3)
            texto.move_to([x_piso, self.off_indice - 0.3, 0])
            self.piso = VGroup(reja, texto)
            self.add(self.piso)
        else:
            self.piso = VGroup()

    # -------------------------------------------------------------- #

    def posicionar(self, x_centro: float, y_suelo: float) -> HileraBarriles:
        """Mueve la hilera dejando el suelo exactamente en `y_suelo`.

        Se usa `shift` (y nunca `scale`) porque los offsets de las filas de
        rotulos estan medidos respecto del suelo en unidades sin escalar.
        """
        self.shift(
            [
                x_centro - self.cajas.get_center()[0],
                y_suelo - self.suelo.get_center()[1],
                0,
            ]
        )
        return self

    def _y(self, offset: float) -> float:
        return self.suelo.get_center()[1] + offset

    def x_de(self, j: int) -> float:
        """x del centro del barril `j` (0-based)."""
        return self.cajas[j].get_center()[0]

    def _nuevo_relleno(self, j: int, cantidad: int) -> Rectangle:
        caja = self.cajas[j]
        alto = max(0.02, caja.height * cantidad / self.capacidades[j])
        rect = Rectangle(
            width=caja.width - 0.09,
            height=alto,
            stroke_width=0,
            fill_color=VINO,
            fill_opacity=0.0 if cantidad == 0 else 0.92,
        )
        rect.move_to(caja.get_bottom() + UP * (alto / 2))
        return rect

    def _nuevo_contenido(self, j: int, cantidad: int) -> Text:
        txt = Text(
            str(cantidad),
            font=FUENTE_MONO,
            color=VINO_CLARO if cantidad else TENUE,
            font_size=self.tam,
        )
        txt.move_to([self.x_de(j), self._y(self.off_contenido), 0])
        return txt

    def actualizar(self, escena: Scene, nuevos, tiempo: float = 0.9) -> None:
        anims = []
        for j, cantidad in enumerate(nuevos):
            if cantidad == self.contenido[j]:
                continue
            anims.append(Transform(self.rellenos[j], self._nuevo_relleno(j, cantidad)))
            anims.append(
                Transform(self.contenidos_txt[j], self._nuevo_contenido(j, cantidad))
            )
        self.contenido = list(nuevos)
        if anims:
            escena.play(*anims, run_time=tiempo)

    def chorro(self, j: int, texto: str, largo: float = 0.9, lado=UP) -> VGroup:
        """La flecha del vinicultor cayendo sobre el barril `j` (0-based)."""
        x = self.x_de(j)
        y = self._y(self.off_contenido + 0.28)
        flecha = Arrow(
            start=[x, y + largo, 0],
            end=[x, y + 0.05, 0],
            buff=0.0,
            stroke_width=6,
            color=VINO_CLARO,
            max_tip_length_to_length_ratio=0.3,
        )
        etiqueta = Text(texto, font=FUENTE_MONO, color=VINO_CLARO, font_size=self.tam + 2)
        etiqueta.next_to(flecha, lado, buff=0.12)
        return VGroup(flecha, etiqueta)

    def desborde(self, desde: int, hasta: int, texto: str = "desborda") -> VGroup:
        """Flecha que baja del barril `desde` al `hasta` (0-based, hasta < desde)."""
        y = self._y(self.off_contenido + 0.34)
        flecha = Arrow(
            start=[self.x_de(desde), y, 0],
            end=[self.x_de(hasta), y, 0],
            buff=0.05,
            stroke_width=4,
            color=DESTACADO,
            max_tip_length_to_length_ratio=0.18,
        )
        etiqueta = Text(texto, font=FUENTE_MONO, color=DESTACADO, font_size=self.tam - 3)
        etiqueta.next_to(flecha, UP, buff=0.08)
        return VGroup(flecha, etiqueta)

    def marcar_rango(self, izq: int, der: int, color=DESTACADO) -> Rectangle:
        """Recuadro sobre los barriles `izq..der` (1-based)."""
        x0 = self.cajas[izq - 1].get_left()[0] - 0.10
        x1 = self.cajas[der - 1].get_right()[0] + 0.10
        y0 = self._y(self.off_cap - 0.18)
        y1 = self._y(self.off_contenido + 0.24)
        rect = Rectangle(
            width=x1 - x0,
            height=y1 - y0,
            stroke_color=color,
            stroke_width=2.5,
            fill_color=color,
            fill_opacity=0.10,
        )
        rect.round_corners(0.10)
        rect.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
        return rect


class ArbolChico(VGroup):
    """Segment tree completo dibujado sobre una potencia de dos de hojas."""

    def __init__(
        self,
        etiquetas_hojas,
        ancho: float = 10.0,
        alto: float = 2.7,
        tam: float = 16,
        ancho_nodo: float = 0.92,
        alto_nodo: float = 0.42,
    ):
        super().__init__()
        self.h = len(etiquetas_hojas)
        self.niveles = self.h.bit_length() - 1
        self.ancho = ancho
        self.alto = alto
        self.tam = tam
        self.dx = ancho / (self.h - 1)
        self.dy = alto / self.niveles

        self.cajas: dict[int, Rectangle] = {}
        self.textos: dict[int, Text] = {}
        aristas = VGroup()
        cajas = VGroup()
        textos = VGroup()

        for i in range(1, 2 * self.h):
            centro = self.centro_de(i)
            caja = Rectangle(
                width=ancho_nodo,
                height=alto_nodo,
                stroke_color=TENUE,
                stroke_width=2,
                fill_color=FONDO_NODO,
                fill_opacity=1.0,
            )
            caja.round_corners(0.09)
            caja.move_to(centro)
            etiqueta = (
                etiquetas_hojas[i - self.h] if i >= self.h else self._suma_hojas(i, etiquetas_hojas)
            )
            texto = Text(str(etiqueta), font=FUENTE_MONO, color=TINTA, font_size=tam)
            if texto.width > ancho_nodo - 0.16:
                texto.scale_to_fit_width(ancho_nodo - 0.16)
            texto.move_to(centro)
            self.cajas[i] = caja
            self.textos[i] = texto
            cajas.add(caja)
            textos.add(texto)
            if i > 1:
                padre = self.centro_de(i // 2)
                aristas.add(
                    Line(
                        [padre[0], padre[1] - alto_nodo / 2, 0],
                        [centro[0], centro[1] + alto_nodo / 2, 0],
                        color=TENUE,
                        stroke_width=1.6,
                    ).set_opacity(0.6)
                )
        self.add(aristas, cajas, textos)
        self.aristas = aristas

    def _suma_hojas(self, i: int, etiquetas) -> int:
        lo, hi = self.rango_de(i)
        return sum(etiquetas[lo:hi])

    def rango_de(self, i: int) -> tuple[int, int]:
        """Hojas [lo, hi) que cubre el nodo `i`."""
        nivel = i.bit_length() - 1
        span = self.h >> nivel
        lo = (i - (1 << nivel)) * span
        return lo, lo + span

    def centro_de(self, i: int):
        nivel = i.bit_length() - 1
        lo, hi = self.rango_de(i)
        x = -self.ancho / 2 + (lo + (hi - lo - 1) / 2) * self.dx
        y = self.alto / 2 - nivel * self.dy
        return [x, y, 0]

    def es_hoja(self, i: int) -> bool:
        return i >= self.h

    def marca(self, i: int, texto: str, color=DESTACADO, lado=None) -> VGroup:
        """Marca perezosa colgada del nodo `i`.

        Las hojas la reciben abajo; los nodos internos al costado, para no
        pisar las cajas del nivel de abajo.
        """
        if lado is None:
            lado = DOWN if self.es_hoja(i) else RIGHT
        etiqueta = pastilla(texto, color=color, tam=self.tam - 2)
        etiqueta.next_to(self.cajas[i], lado, buff=0.10)
        return etiqueta


# --------------------------------------------------------------------------- #


class ProblemaM(Scene):
    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.armar_tablero()
        self.correr_caso()
        self.cerrar()

    # ------------------------------------------------------------------ #

    def presentar(self) -> None:
        placa = portada(
            "M",
            "Mendocinos maniobrando malbec",
            "un segment tree que llena con desborde y vacia de un saque",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=1.0)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema M - Mendocinos maniobrando malbec", ENUNCIADO)
        relato.mostrar(self, espera=tiempo_de_lectura(relato.texto_plano) * 0.85)

        # Se compone la pagina entera y recien ahi se escala una sola vez, para
        # que toda la tipografia quede consistente.
        formato = PaginaEnunciado(
            "Entrada y salida", ENTRADA_SALIDA, alto_max=99, con_pista=False
        )
        rotulo_ej = Text(
            "Ejemplo", font=FUENTE_TEXTO, weight="BOLD", color=ACENTO_2, font_size=24
        )
        col_in = VGroup(
            Text("entrada", font=FUENTE_TEXTO, color=TENUE, font_size=20),
            Paragraph(
                *EJEMPLO_ENTRADA,
                font=FUENTE_MONO,
                color=TINTA,
                font_size=21,
                line_spacing=0.6,
                alignment="left",
            ),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        col_out = VGroup(
            Text("salida", font=FUENTE_TEXTO, color=TENUE, font_size=20),
            Paragraph(
                *EJEMPLO_SALIDA,
                font=FUENTE_MONO,
                color=DESTACADO,
                font_size=21,
                line_spacing=0.6,
                alignment="left",
            ),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        col_out.next_to(col_in, RIGHT, buff=2.2).align_to(col_in, UP)
        tabla = VGroup(col_in, col_out)
        ejemplos = VGroup(rotulo_ej, tabla).arrange(DOWN, aligned_edge=LEFT, buff=0.3)

        pagina = VGroup(formato, ejemplos, formato.pista).arrange(
            DOWN, aligned_edge=LEFT, buff=0.5
        )
        if pagina.height > 6.7:
            pagina.scale_to_fit_height(6.7)
        pagina.move_to(ORIGIN)

        self.play(FadeIn(pagina, shift=UP * 0.2), run_time=0.9)
        self.wait(tiempo_de_lectura(formato.texto_plano) * 0.8 + 2.0)
        self.play(FadeOut(pagina), run_time=0.6)

    # ------------------------------------------------------------------ #

    def explicar_idea(self) -> None:
        self._idea_cascada()
        self._idea_bloques()
        self._idea_marca()
        self._idea_cierre()

    @staticmethod
    def _partes(hilera: HileraBarriles) -> tuple:
        """Las piezas de la hilera que entran y salen de escena por separado."""
        return (
            hilera.suelo,
            hilera.ladera,
            hilera.cajas,
            hilera.rotulos,
            hilera.contenidos_txt,
            hilera.piso,
            hilera.rellenos,
        )

    def _aparecer_hilera(self, hilera: HileraBarriles, tiempo: float = 1.2) -> None:
        self.play(
            Create(hilera.suelo),
            FadeIn(hilera.ladera),
            FadeIn(hilera.cajas, lag_ratio=0.1),
            FadeIn(hilera.rotulos, lag_ratio=0.05),
            FadeIn(hilera.contenidos_txt, lag_ratio=0.05),
            FadeIn(hilera.piso),
            run_time=tiempo,
        )
        self.add(hilera.rellenos)

    def _idea_cascada(self) -> None:
        cabecera = subtitulo(
            "Lo directo: seguir la cascada, barril por barril.", tam=30
        ).to_edge(UP, buff=0.7)
        self.play(Write(cabecera), run_time=1.0)

        hilera = HileraBarriles(CAPS_IDEA, ancho=0.68, alto_max=1.5, sep=0.36, tam=19)
        hilera.posicionar(-0.4, -1.9)
        self._aparecer_hilera(hilera)

        chorro = hilera.chorro(5, "20 L")
        self.play(FadeIn(chorro, shift=DOWN * 0.25), run_time=0.7)

        # La cascada, un barril a la vez: 20 litros entrando por el barril 6.
        pasos = [
            [0, 0, 0, 0, 0, 3, 0, 0],
            [0, 0, 0, 0, 6, 3, 0, 0],
            [0, 0, 0, 4, 6, 3, 0, 0],
            [0, 0, 2, 4, 6, 3, 0, 0],
            [0, 5, 2, 4, 6, 3, 0, 0],
        ]
        contador = Text("pasos: 0", font=FUENTE_MONO, color=TENUE, font_size=24)
        contador.move_to([5.05, 0.6, 0])
        self.play(FadeIn(contador), run_time=0.4)
        for k, estado in enumerate(pasos, start=1):
            nuevo = Text(
                f"pasos: {k}", font=FUENTE_MONO, color=TENUE, font_size=24
            ).move_to(contador)
            self.play(Transform(contador, nuevo), run_time=0.12)
            hilera.actualizar(self, estado, tiempo=0.34)

        aviso = VGroup(
            Text(
                "un solo deposito puede tocar los N barriles",
                font=FUENTE_TEXTO,
                color=TINTA,
                font_size=27,
            ),
            Text(
                "N · M  =  2·10^5 · 2·10^5  =  4·10^10",
                font=FUENTE_MONO,
                color=NEGATIVO,
                font_size=30,
            ),
        ).arrange(DOWN, buff=0.28)
        aviso.next_to(cabecera, DOWN, buff=0.45)
        self.play(FadeOut(chorro), FadeOut(contador), run_time=0.4)
        self.play(FadeIn(aviso[0], shift=UP * 0.2), run_time=0.7)
        self.play(Write(aviso[1]), run_time=0.9)
        self.wait(1.5)

        self.play(
            FadeOut(aviso),
            FadeOut(cabecera),
            *[FadeOut(m) for m in self._partes(hilera)],
            run_time=0.6,
        )

    def _idea_bloques(self) -> None:
        cabecera = subtitulo(
            "Pero «los barriles 1 a 6» son solo dos bloques del segment tree.", tam=29
        ).to_edge(UP, buff=0.5)
        self.play(Write(cabecera), run_time=1.1)

        hilera = HileraBarriles(CAPS_IDEA, ancho=0.60, alto_max=1.15, sep=0.30, tam=17)
        hilera.posicionar(0.0, -3.05)
        self._aparecer_hilera(hilera, tiempo=0.9)

        arbol = ArbolChico(CAPS_IDEA, ancho=8.6, alto=2.1, tam=16)
        arbol.move_to([0, 1.25, 0])
        rotulo_arbol = Text(
            "cada nodo: capacidad libre del bloque",
            font=FUENTE_TEXTO,
            color=TENUE,
            font_size=20,
        )
        rotulo_arbol.next_to(arbol, UP, buff=0.16)
        self.play(FadeIn(arbol, lag_ratio=0.02), FadeIn(rotulo_arbol), run_time=1.2)
        self.wait(0.5)

        # El rango [1..6] se parte en el bloque de las hojas 4-5 y el de 0-3.
        bloque_alto, bloque_bajo = 6, 2  # indices heap: hojas [4,6) y [0,4)
        marco_alto = self._marco_bloque(arbol, bloque_alto, ACENTO)
        marco_bajo = self._marco_bloque(arbol, bloque_bajo, ACENTO_2)
        rango_alto = hilera.marcar_rango(5, 6, color=ACENTO)
        rango_bajo = hilera.marcar_rango(1, 4, color=ACENTO_2)
        self.play(
            Create(marco_alto), Create(rango_alto), Create(marco_bajo), Create(rango_bajo),
            run_time=1.0,
        )
        self.wait(0.6)

        chorro = hilera.chorro(5, "20 L", largo=0.28, lado=RIGHT)
        self.play(FadeIn(chorro, shift=DOWN * 0.25), run_time=0.6)

        # Primero el bloque del lado de la cumbre, despues el de la base.
        marca_alto = arbol.marca(bloque_alto, "+9", color=ACENTO)
        paso_alto = Text(
            "libre 9  ->  se lleva 9,  resto 11",
            font=FUENTE_MONO,
            color=ACENTO,
            font_size=22,
        ).move_to([0, -0.60, 0])
        self.play(FadeIn(marca_alto, scale=1.3), FadeIn(paso_alto), run_time=0.8)
        hilera.actualizar(self, [0, 0, 0, 0, 6, 3, 0, 0], tiempo=0.7)
        self.wait(0.4)

        marca_bajo = arbol.marca(bloque_bajo, "+11", color=ACENTO_2)
        paso_bajo = Text(
            "libre 14  ->  se lleva 11,  resto 0",
            font=FUENTE_MONO,
            color=ACENTO_2,
            font_size=22,
        ).move_to(paso_alto)
        self.play(
            FadeOut(paso_alto), FadeIn(paso_bajo), FadeIn(marca_bajo, scale=1.3), run_time=0.8
        )
        hilera.actualizar(self, [0, 5, 2, 4, 6, 3, 0, 0], tiempo=0.8)
        self.wait(0.8)

        remate = Text(
            "dos marcas, O(1) cada una: nadie mira adentro de los bloques",
            font=FUENTE_TEXTO,
            color=DESTACADO,
            font_size=25,
        ).move_to([0, -0.60, 0])
        self.play(FadeOut(paso_bajo), FadeIn(remate, shift=UP * 0.2), run_time=0.8)
        self.wait(1.5)

        self.play(
            FadeOut(remate),
            FadeOut(chorro),
            FadeOut(rango_alto),
            FadeOut(rango_bajo),
            FadeOut(marco_alto),
            FadeOut(marca_alto),
            FadeOut(rotulo_arbol),
            FadeOut(cabecera),
            run_time=0.6,
        )
        self.arbol_idea = arbol
        self.hilera_idea = hilera
        self.marco_bajo = marco_bajo
        self.marca_bajo = marca_bajo

    def _idea_marca(self) -> None:
        arbol, hilera = self.arbol_idea, self.hilera_idea
        cabecera = subtitulo(
            "¿Y si despues hay que mirar adentro? La marca se parte sola.", tam=29
        ).to_edge(UP, buff=0.5)
        self.play(Write(cabecera), run_time=1.0)

        # El bloque de las hojas 0-3 empuja su marca hacia sus dos hijos.
        marca_der = arbol.marca(5, "+6", color=ACENTO_2)
        marca_izq = arbol.marca(4, "+5", color=ACENTO_2)
        explicacion = Text(
            "primero el hijo de la cumbre: min(11, libre 6) = 6;  al otro, 5",
            font=FUENTE_MONO,
            color=ACENTO_2,
            font_size=21,
        ).move_to([0, -0.85, 0])
        self.play(
            FadeOut(self.marca_bajo, shift=DOWN * 0.2),
            FadeIn(marca_der, scale=1.3),
            FadeIn(marca_izq, scale=1.3),
            FadeIn(explicacion),
            run_time=1.1,
        )
        self.wait(1.5)

        # El enologo: los mismos bloques, con la marca contraria.
        cabecera_2 = subtitulo(
            "El enólogo usa los mismos bloques con la marca «vaciate».", tam=29
        ).to_edge(UP, buff=0.5)
        rango = hilera.marcar_rango(2, 5, color=NEGATIVO)
        marcas_v = VGroup(
            *[arbol.marca(i, "vaciar", color=NEGATIVO) for i in (9, 5, 12)]
        )
        respuesta = Text(
            "la respuesta es la suma de esos bloques:  5 + (2+4) + 6  =  17",
            font=FUENTE_MONO,
            color=NEGATIVO,
            font_size=21,
        ).move_to(explicacion)
        self.play(
            Transform(cabecera, cabecera_2),
            FadeOut(explicacion),
            FadeOut(marca_der),
            FadeOut(marca_izq),
            FadeOut(self.marco_bajo),
            run_time=0.7,
        )
        self.play(Create(rango), FadeIn(marcas_v, lag_ratio=0.2), run_time=0.9)
        self.play(FadeIn(respuesta, shift=UP * 0.15), run_time=0.7)
        hilera.actualizar(self, [0, 0, 0, 0, 0, 3, 0, 0], tiempo=0.8)
        self.wait(1.5)

        desvanecer_todo(self, tiempo=0.6)

    def _idea_cierre(self) -> None:
        piezas = VGroup(
            Text(
                "El piso es el barril 0, con capacidad infinita:",
                font=FUENTE_TEXTO,
                color=TINTA,
                font_size=30,
            ),
            Text(
                "el excedente nunca se cae del arreglo.",
                font=FUENTE_TEXTO,
                color=TINTA,
                font_size=30,
            ),
            Text(
                "Cada dia:  O(log N)",
                font=FUENTE_MONO,
                color=POSITIVO,
                font_size=38,
            ),
        ).arrange(DOWN, buff=0.32)
        self.play(FadeIn(piezas[0], shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(piezas[1], shift=UP * 0.2), run_time=0.7)
        self.play(Write(piezas[2]), run_time=0.9)
        self.wait(1.4)
        self.play(FadeOut(piezas), run_time=0.6)

    def _marco_bloque(self, arbol: ArbolChico, i: int, color) -> Rectangle:
        """Recuadro alrededor del subarbol colgado del nodo `i`."""
        lo, hi = arbol.rango_de(i)
        arriba = arbol.cajas[i].get_top()[1] + 0.14
        abajo = arbol.cajas[arbol.h + lo].get_bottom()[1] - 0.14
        izq = arbol.cajas[arbol.h + lo].get_left()[0] - 0.14
        der = arbol.cajas[arbol.h + hi - 1].get_right()[0] + 0.14
        rect = Rectangle(
            width=der - izq,
            height=arriba - abajo,
            stroke_color=color,
            stroke_width=2.5,
            fill_color=color,
            fill_opacity=0.07,
        )
        rect.round_corners(0.12)
        rect.move_to([(izq + der) / 2, (arriba + abajo) / 2, 0])
        return rect

    # ------------------------------------------------------------------ #

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.3, tam_fuente=14)
        self.panel.to_edge(LEFT, buff=0.35)
        self.panel.aparecer(self)

        self.hilera = HileraBarriles(
            CAPACIDADES, ancho=0.62, alto_max=1.35, sep=0.34, tam=17, con_ladera=False
        )
        self.hilera.posicionar(3.9, 0.35)
        self._aparecer_hilera(self.hilera, tiempo=1.1)

        self.vars = PanelVariables(["dia", "resto", "total"], tam=24)
        self.vars.move_to([0.85, -1.85, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.6)

        self.terminal = Terminal(ancho=4.0, alto=1.7)
        self.terminal.move_to([4.95, -1.85, 0])
        self.terminal.mostrar_marco(self)

        self.rotulo_caso = Text(
            "M1.in", font=FUENTE_MONO, color=ACENTO, font_size=24
        ).move_to([3.9, 3.6, 0])
        self.play(FadeIn(self.rotulo_caso, shift=DOWN * 0.15), run_time=0.5)
        self.wait(0.2)

    # ------------------------------------------------------------------ #

    def correr_caso(self) -> None:
        respuestas: list[int] = []
        for k, (tipo, a, b, estado, extra) in enumerate(DIAS, start=1):
            rapido = k >= 5
            if tipo == 1:
                self.dia_deposito(k, a, b, estado, extra, rapido)
            else:
                respuestas.append(self.dia_retiro(k, a, b, estado, extra, rapido))
        assert respuestas == SALIDA_ESPERADA, (
            f"M1.in: se esperaba {SALIDA_ESPERADA}, salio {respuestas}"
        )

    def _encabezar_dia(self, k: int, texto: str) -> Text:
        titulo_dia = Text(
            f"dia {k}:  {texto}", font=FUENTE_MONO, color=DESTACADO, font_size=23
        ).move_to([3.9, 3.25, 0])
        self.play(FadeIn(titulo_dia, shift=DOWN * 0.12), run_time=0.35)
        return titulo_dia

    def dia_deposito(
        self, k: int, barril: int, litros: int, estado, al_piso: int, rapido: bool
    ) -> None:
        cabecera = self._encabezar_dia(k, f"1 {barril} {litros}")
        self.terminal.limpiar(self)
        self.terminal.escribir_entrada(self, f"1 {barril} {litros}", tiempo=0.4)
        self.vars.asignar(self, "dia", k, color=ACENTO, tiempo=0.3)
        self.vars.asignar(self, "resto", litros, color=VINO_CLARO, tiempo=0.3)

        antes = list(self.hilera.contenido)
        chorro = self.hilera.chorro(barril - 1, f"{litros} L", largo=0.42)
        self.play(FadeIn(chorro, shift=DOWN * 0.2), run_time=0.45)

        if rapido:
            self.panel.ir_a(self, L_LLENAR_APLICAR, tiempo=0.3)
        else:
            self.panel.ir_a(self, L_LLENAR_DEF, tiempo=0.35)
            self.panel.ir_a(self, L_LLENAR_ENTERO, tiempo=0.3)
            self.panel.ir_a(self, L_LLENAR_BAJAR, tiempo=0.3)
            self.panel.ir_a(self, L_LLENAR_DER, tiempo=0.3)
            self.panel.ir_a(self, L_LLENAR_C, tiempo=0.3)
            self.panel.ir_a(self, L_LLENAR_APLICAR, tiempo=0.3)

        self.hilera.actualizar(self, estado, tiempo=0.85)
        self.play(FadeOut(chorro), run_time=0.3)

        # Si el malbec bajo mas de un barril, se dibuja el desborde. Se mira el
        # delta contra el estado anterior: un barril que ya estaba lleno no
        # cuenta como "recibio".
        recibieron = [j for j in range(barril) if estado[j] > antes[j]]
        extras = []
        if recibieron and min(recibieron) < barril - 1:
            flecha = self.hilera.desborde(barril - 1, min(recibieron))
            extras.append(flecha)
            self.play(Create(flecha[0]), FadeIn(flecha[1]), run_time=0.5)
            if not rapido:
                self.panel.ir_a(self, L_LLENAR_IZQ, tiempo=0.3)

        if al_piso:
            perdido = Text(
                f"{al_piso} al piso",
                font=FUENTE_MONO,
                color=NEGATIVO,
                font_size=19,
            ).next_to(self.hilera.piso, DOWN, buff=0.14)
            extras.append(perdido)
            self.play(FadeIn(perdido, shift=UP * 0.12), run_time=0.45)

        self.vars.asignar(self, "resto", 0, color=TENUE, tiempo=0.3)
        self.wait(0.5 if rapido else 0.8)
        self.play(*[FadeOut(m) for m in extras], FadeOut(cabecera), run_time=0.4)

    def dia_retiro(
        self, k: int, izq: int, der: int, estado, esperado: int, rapido: bool
    ) -> int:
        cabecera = self._encabezar_dia(k, f"2 {izq} {der}")
        self.terminal.limpiar(self)
        self.terminal.escribir_entrada(self, f"2 {izq} {der}", tiempo=0.4)
        self.vars.asignar(self, "dia", k, color=ACENTO, tiempo=0.3)

        marca = self.hilera.marcar_rango(izq, der)
        self.play(Create(marca), run_time=0.5)

        obtenido = sum(self.hilera.contenido[izq - 1 : der])
        if rapido:
            self.panel.ir_a(self, L_TOMAR_CUANTO, tiempo=0.3)
        else:
            self.panel.ir_a(self, L_TOMAR_DEF, tiempo=0.35)
            self.panel.ir_a(self, L_TOMAR_BAJAR, tiempo=0.3)
            self.panel.ir_a(self, L_TOMAR_ENTERO, tiempo=0.3)
            self.panel.ir_a(self, L_TOMAR_CUANTO, tiempo=0.3)

        self.vars.asignar(self, "total", obtenido, color=DESTACADO, tiempo=0.4)
        self.panel.ir_a(self, L_TOMAR_VACIAR, tiempo=0.3)
        self.hilera.actualizar(self, estado, tiempo=0.75)

        self.terminal.escribir_salida(self, str(obtenido), color=POSITIVO, tiempo=0.5)
        assert obtenido == esperado, f"dia {k}: se esperaba {esperado}, salio {obtenido}"
        tilde = tilde_ok().next_to(self.terminal.texto_out, RIGHT, buff=0.5)
        self.play(FadeIn(tilde, scale=1.5), Flash(tilde, color=POSITIVO), run_time=0.6)
        self.wait(0.6 if rapido else 0.9)

        self.play(FadeOut(marca), FadeOut(tilde), FadeOut(cabecera), run_time=0.4)
        self.vars.asignar(self, "total", "-", color=TENUE, tiempo=0.25)
        return obtenido

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("Mendocinos maniobrando malbec", tam=38),
            subtitulo(
                "La cascada no se sigue barril por barril: se le entrega a bloques enteros.",
                tam=27,
            ),
            subtitulo(
                "Un lazy que sabe partirse en dos, y el piso como barril 0 infinito.",
                tam=27,
            ),
            subtitulo("7 dias, 3 respuestas, 3 aciertos.", tam=25),
        ).arrange(DOWN, buff=0.35)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.2)
        self.play(FadeIn(cierre[2], shift=UP * 0.15), run_time=0.8)
        self.play(FadeIn(cierre[3]), run_time=0.6)
        self.wait(1.8)
        self.play(FadeOut(cierre), run_time=0.8)
