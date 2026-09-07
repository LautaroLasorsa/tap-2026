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
    bloque,
    configurar,
    desvanecer_todo,
    portada,
    subtitulo,
    tiempo_de_lectura,
    tilde_ok,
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

# Ejemplo chico para el arbol de verdad en vivo: 3 barriles (+piso) = 4 hojas.
# Un arbol de 8 hojas no le entra en pantalla, legible, a las cuatro cosas que
# guarda cada posicion (cap, suma, lz_llenar, lz_borrar) a la vez: mejor un
# arbol chico legible que uno completo ilegible.
#
# Indices heap (lar=4, 2 niveles): 1:[piso..b3] 2:[piso,b1] 3:[b2,b3]
#                                  4:piso 5:b1 6:b2 7:b3
#
# mostrar_arbol_real() anima estas 4 operaciones sobre ese arbol. Los numeros
# de abajo no se inventaron: son los que deja _verificar_arbol_real al correr
# el M/solucion.py real (ver esa funcion, mas abajo).
CAPACIDADES_ARBOL = [4, 6, 5]
NOMBRES_HOJAS_ARBOL = ["piso", "b1", "b2", "b3"]


def _verificar_arbol_real() -> None:
    """Corre el algoritmo real y confirma los numeros que anima mostrar_arbol_real.

    Nada de lo que se muestra en esa seccion sale de la cabeza: si el segment
    tree de M/solucion.py cambiara de comportamiento, esto se rompe antes de
    llegar a animar nada incorrecto.
    """
    from M.solucion import ArbolDeBarriles

    arbol = ArbolDeBarriles(CAPACIDADES_ARBOL)
    assert arbol.lar == 4, "el ejemplo esta pensado para un arbol de 4 hojas"

    arbol.depositar(2, 8)  # op 1: 8 L al barril 2 (cap 6) -> rebalsa
    assert arbol.lz_llenar[6] == 6 and arbol._total(6) == 6, (
        "b2 (hoja 6) se marca hasta su propio tope (cap 6), en su propia hoja"
    )
    assert arbol.lz_llenar[2] == 2 and arbol._total(2) == 2, (
        "el litro que sobra (8-6=2) marca de una el bloque piso+b1 (nodo 2), sin bajar mas"
    )
    assert arbol.suma[3] == 6 and arbol.suma[1] == 8

    arbol.depositar(1, 3)  # op 2: 3 L directo al bloque piso+b1 -> compone
    assert arbol.lz_llenar[2] == 5, "compone arriba del +2 que ya habia (2+3=5), no lo pisa"
    assert arbol.suma[1] == 11

    llevado = arbol.tomar(1, 3)  # op 3: el enologo se lleva b1+b2+b3 entero
    assert llevado == 10
    assert arbol.lz_borrar[3] and arbol._total(3) == 0 and arbol.suma[3] == 6, (
        "el rango [1,3] cubre el bloque b2+b3 (nodo 3) ENTERO: se vacia de una, en "
        "O(1), sin bajar -- su suma vieja (6) queda tachada, stale, pero legible"
    )
    assert arbol.lz_borrar[5] and arbol._total(5) == 0, (
        "el bloque piso+b1 (nodo 2) si hay que bajarlo: reparte su +5 al hijo "
        "derecho (b1, hasta su cap 4) y al piso (el resto); al toque el vaciar de "
        "la misma operacion tapa ese +4 recien asentado en b1"
    )
    assert arbol.lz_llenar[4] == 1 and not arbol.lz_borrar[4], (
        "el piso se queda con el litro que no entraba en b1, y a nadie se le ocurre vaciarlo"
    )
    assert arbol.suma[2] == 1 and arbol.suma[1] == 1
    assert not arbol.lz_borrar[6] and arbol.lz_llenar[6] == 6, (
        "b2 (hoja 6) ni se entera: su +6 de la op 1 sigue colgado, intacto, tapado "
        "por el vaciar de su padre (nodo 3) que todavia no bajo hasta aca"
    )

    arbol.depositar(2, 3)  # op 4: 3 L a b2 -> primero hay que bajar el vaciar de nodo3
    assert not arbol.lz_borrar[3] and arbol.suma[3] == 3, (
        "depositar obliga a bajar el vaciar de nodo3 antes de entrar: se reparte a "
        "b2 y b3 (ambos en 0, nada que repartir) y nodo3 se queda sin lazy propio"
    )
    assert arbol.lz_borrar[7] and arbol._total(7) == 0, "b3 tambien se vacia, sin nada nuevo"
    assert arbol.lz_borrar[6] and arbol.lz_llenar[6] == 3, (
        "en b2 el vaciar bajado PISA el +6 viejo (ya no compone con el); recien ahi "
        "el +3 nuevo se compone ENCIMA de ese vaciar sin apagarlo: total(b2) pasa a "
        "valer 3 (el +3 solo), no 3 mas la suma vieja"
    )
    assert arbol.contenidos() == [0, 3, 0]


_verificar_arbol_real()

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
        self.ancho_nodo = ancho_nodo
        self.alto_nodo = alto_nodo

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
            texto = self._texto_nodo(etiqueta, centro)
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

    def _texto_nodo(self, valor, centro) -> Text:
        """Texto de un nodo, centrado y achicado si no entra en la caja.

        Factorizado para que las subclases (que reemplazan el numero de un
        nodo en vivo, como ArbolSegmentos) no dupliquen esta cuenta.
        """
        texto = Text(str(valor), font=FUENTE_MONO, color=TINTA, font_size=self.tam)
        if texto.width > self.ancho_nodo - 0.16:
            texto.scale_to_fit_width(self.ancho_nodo - 0.16)
        texto.move_to(centro)
        return texto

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


class ArbolSegmentos(ArbolChico):
    """El arbol de verdad en movimiento: las cuatro cosas que guarda cada nodo.

    Cada posicion de ArbolDeBarriles (ver M/solucion.py) tiene cuatro campos:
    `cap` (capacidad total del subarbol, fija de por vida), `suma` (litros ya
    confirmados -- en una hoja esto nunca se toca, se queda en 0 para
    siempre: una hoja no tiene hijos a quien devolverle una marca), y dos
    marcas perezosas independientes: `lz_llenar` (litros por absorber, se
    van sumando) y `lz_borrar` (si esta prendida, `suma` se descarta entero y
    lo unico que vale es `lz_llenar`). Cada nodo dibuja tres filas -- cap
    (fija, arriba), suma (solo en los internos, al medio) y el total real
    `_total(i)` (abajo, el numero grande) -- mas dos badges independientes,
    uno por cada marca perezosa, que pueden estar los dos prendidos a la vez.
    """

    #: cap >= esto se pinta como "sin fondo": el piso tiene cap = 2**60.
    UMBRAL_SIN_FONDO = 10**9

    def __init__(self, caps_hojas, nombres_hojas, **kwargs):
        super().__init__([0] * len(caps_hojas), **kwargs)
        self.marcas_llenar: dict[int, VGroup] = {}
        self.marcas_borrar: dict[int, VGroup] = {}
        self.sumas: dict[int, Text] = {}
        self.tachones: dict[int, Line] = {}
        self.dy_total: dict[int, float] = {}
        self.cap_de: dict[int, int] = {
            i: self._suma_hojas(i, caps_hojas) for i in range(1, 2 * self.h)
        }
        for i in range(1, 2 * self.h):
            self._armar_nodo(i, nombres_hojas)

    def _texto_cap(self, i: int) -> str:
        cap = self.cap_de[i]
        return "sin fondo" if cap >= self.UMBRAL_SIN_FONDO else f"cap {cap}"

    def _armar_nodo(self, i: int, nombres_hojas) -> None:
        """Cap (fija, arriba), suma confirmada (al medio) y total (abajo)."""
        centro = self.centro_de(i)

        if self.es_hoja(i):
            nombre = nombres_hojas[i - self.h]
            texto_cap = nombre if nombre == "piso" else f"{nombre} - {self._texto_cap(i)}"
        else:
            texto_cap = self._texto_cap(i)
        etq_cap = Text(texto_cap, font=FUENTE_MONO, color=TENUE, font_size=self.tam - 5)
        if etq_cap.width > self.ancho_nodo - 0.12:
            etq_cap.scale_to_fit_width(self.ancho_nodo - 0.12)
        etq_cap.move_to([centro[0], centro[1] + 0.32, 0])
        self.add(etq_cap)

        texto_suma = Text("suma 0", font=FUENTE_MONO, color=TINTA, font_size=self.tam - 4)
        texto_suma.move_to([centro[0], centro[1] + 0.02, 0])
        self.sumas[i] = texto_suma
        self.add(texto_suma)

        self.dy_total[i] = -0.30
        self.textos[i].become(self._texto_total(i, 0))

    # ------------------------------------------------------------------ #
    # Helpers de bajo nivel
    # ------------------------------------------------------------------ #

    def _reposicionar_badges(self, i: int) -> None:
        """Los badges activos de `i` (llenar, borrar) se apilan sin pisarse."""
        activos = [b for b in (self.marcas_llenar.get(i), self.marcas_borrar.get(i)) if b]
        caja = self.cajas[i]
        for orden, badge in enumerate(activos):
            if self.es_hoja(i):
                y = caja.get_bottom()[1] - 0.20
                paso = max(b.width for b in activos) + 0.14
                x0 = caja.get_center()[0] - paso * (len(activos) - 1) / 2
                badge.move_to([x0 + orden * paso, y, 0])
            else:
                x = caja.get_right()[0] + 0.22 + orden * (badge.width + 0.16)
                badge.move_to([x, caja.get_center()[1], 0])

    def _tachon(self, i: int) -> Line:
        """Tacha el `suma` de `i`, que dejo de contar por un vaciar pendiente.

        El numero queda en TINTA a proposito: lo unico que lo marca es la
        linea. Atenuarlo ademas lo hacia ilegible, y el punto del beat es que
        se lea el `suma` viejo al lado del total nuevo.
        """
        texto_suma = self.sumas[i]
        linea = Line(
            texto_suma.get_left() + LEFT * 0.03,
            texto_suma.get_right() + RIGHT * 0.03,
            color=NEGATIVO,
            stroke_width=2,
        )
        self.tachones[i] = linea
        return linea

    def _texto_total(self, i: int, valor) -> Text:
        centro = self.cajas[i].get_center()
        texto = self._texto_nodo(valor, [centro[0], centro[1] + self.dy_total[i], 0])
        texto.set_color(TENUE if valor == 0 else DESTACADO)
        return texto

    def _texto_suma(self, i: int, suma) -> Text:
        color = TENUE if i in self.tachones else TINTA
        nuevo = Text(f"suma {suma}", font=FUENTE_MONO, color=color, font_size=self.tam - 4)
        nuevo.move_to(self.sumas[i])
        return nuevo

    # ------------------------------------------------------------------ #
    # Las animaciones que dispara el algoritmo real
    # ------------------------------------------------------------------ #

    def resaltar(self, escena: Scene, indices, color=DESTACADO, tiempo: float = 0.6) -> None:
        """Flash breve sobre el BORDE de uno o mas nodos: "el algoritmo paso por
        aca". El `Indicate` de antes pintaba el relleno entero de DESTACADO, y
        sobre ese amarillo el `cap` y el `suma` del nodo quedaban ilegibles --
        justo los numeros que el flash esta seniando."""
        cajas = [self.cajas[i] for i in indices]
        previos = [(c.get_stroke_color(), c.get_stroke_width()) for c in cajas]
        escena.play(
            *[c.animate.set_stroke(color, width=5) for c in cajas], run_time=tiempo / 2
        )
        escena.play(
            *[
                caja.animate.set_stroke(col, width=ancho)
                for caja, (col, ancho) in zip(cajas, previos)
            ],
            run_time=tiempo / 2,
        )

    def actualizar_bottom_up(self, escena: Scene, i: int, suma, tiempo: float = 0.5) -> None:
        """`suma[i] = _total(izq) + _total(der)`: un nodo recalculado de abajo
        hacia arriba nunca tiene lazy propio pendiente, asi que ahi mismo
        total == suma."""
        anims = [Transform(self.textos[i], self._texto_total(i, suma))]
        if not self.es_hoja(i):
            anims.append(Transform(self.sumas[i], self._texto_suma(i, suma)))
        escena.play(*anims, run_time=tiempo)

    def aplicar_llenar(
        self, escena: Scene, i: int, total, texto_badge: str, tiempo: float = 0.6
    ) -> None:
        """`_aplicar(i, borrar=False, litros)`: compone -- el +V viejo se
        reemplaza por el nuevo (que ya incluye lo compuesto), sin tocar un
        `vaciar` que hubiera quedado prendido en `i`."""
        anims = [Transform(self.textos[i], self._texto_total(i, total))]
        vieja = self.marcas_llenar.get(i)
        nueva = pastilla(texto_badge, color=DESTACADO, tam=self.tam - 3)
        if vieja is not None:
            nueva.move_to(vieja)
            anims.append(Transform(vieja, nueva))
            # ojo: Transform(vieja, nueva) muta `vieja` en pantalla para que
            # SE VEA como `nueva`, pero el mobject real que sigue en escena
            # es `vieja` -- si aca pisamos el diccionario con `nueva` (que
            # nunca se agrego a la escena), un FadeOut posterior (bajar_lazy,
            # aplicar_borrar) apaga un mobject fantasma y el badge viejo
            # queda pegado en pantalla para siempre. Dejamos `vieja`.
        else:
            self.marcas_llenar[i] = nueva
            self._reposicionar_badges(i)
            self.add(nueva)
            anims.append(FadeIn(nueva, scale=1.25))
        escena.play(*anims, run_time=tiempo)

    def aplicar_borrar(self, escena: Scene, i: int, tiempo: float = 0.6) -> None:
        """`_aplicar(i, borrar=True, litros=0)`: vaciar REEMPLAZA cualquier +V
        pendiente (no se le suma) y tacha el `suma` de mas abajo, que deja de
        contar -- pero se lo tacha sin taparlo: sigue legible."""
        anims = [Transform(self.textos[i], self._texto_total(i, 0))]
        vieja_llenar = self.marcas_llenar.pop(i, None)
        if vieja_llenar is not None:
            anims.append(FadeOut(vieja_llenar))

        badge_nuevo = i not in self.marcas_borrar
        if badge_nuevo:
            self.marcas_borrar[i] = pastilla("vaciar", color=NEGATIVO, tam=self.tam - 3)

        if i not in self.tachones:
            anims.append(Create(self._tachon(i)))

        self._reposicionar_badges(i)
        if badge_nuevo:
            self.add(self.marcas_borrar[i])
            anims.append(FadeIn(self.marcas_borrar[i], scale=1.25))
        escena.play(*anims, run_time=tiempo)

    def bajar_lazy(
        self,
        escena: Scene,
        i: int,
        hijos: dict | None = None,
        hijos_vaciar=(),
        *,
        suma_i,
        tiempo: float = 0.9,
    ) -> None:
        """`_bajar(i)`: la marca de `i` se reparte entre sus hijos -- primero
        el derecho (`al_der = min(litros, libre_derecho)`), el resto al
        izquierdo -- e `i` se queda sin lazy propio (sea +V o vaciar): su
        `suma` pasa a valer lo recien asentado en los hijos.

        `hijos` = {indice_hijo: (nuevo_total, texto_badge_o_None)} para un
        `i` que tenia un +V pendiente. `hijos_vaciar` = indices de hijos que
        reciben un vaciar (litros 0) cuando `i` tenia el vaciar prendido --
        ese vaciar PISA cualquier +V que el hijo ya tuviera colgado.
        """
        hijos = hijos or {}
        anims = []
        vieja_llenar = self.marcas_llenar.pop(i, None)
        if vieja_llenar is not None:
            anims.append(FadeOut(vieja_llenar))
        vieja_borrar = self.marcas_borrar.pop(i, None)
        if vieja_borrar is not None:
            anims.append(FadeOut(vieja_borrar))
        vieja_tachon = self.tachones.pop(i, None)
        if vieja_tachon is not None:
            anims.append(FadeOut(vieja_tachon))

        badges_nuevos = []
        for hijo, (total, texto_badge) in hijos.items():
            anims.append(Transform(self.textos[hijo], self._texto_total(hijo, total)))
            if texto_badge is not None:
                badge = pastilla(texto_badge, color=DESTACADO, tam=self.tam - 3)
                self.marcas_llenar[hijo] = badge
                badges_nuevos.append((hijo, badge))
        for hijo in hijos_vaciar:
            vieja_hijo = self.marcas_llenar.pop(hijo, None)
            if vieja_hijo is not None:
                anims.append(FadeOut(vieja_hijo))
            anims.append(Transform(self.textos[hijo], self._texto_total(hijo, 0)))
            if hijo not in self.marcas_borrar:
                badge = pastilla("vaciar", color=NEGATIVO, tam=self.tam - 3)
                self.marcas_borrar[hijo] = badge
                badges_nuevos.append((hijo, badge))
            # El vaciar que baja del padre tacha la suma del hijo igual que el
            # que se aplica directo: si no, quedaban tres hojas con `vaciar` y
            # solo una con la suma tachada, y la diferencia no significaba nada.
            if hijo not in self.tachones:
                anims.append(Create(self._tachon(hijo)))
        for hijo, badge in badges_nuevos:
            self._reposicionar_badges(hijo)
            self.add(badge)
            anims.append(FadeIn(badge, scale=1.25))

        anims.append(Transform(self.textos[i], self._texto_total(i, suma_i)))
        if not self.es_hoja(i):
            anims.append(Transform(self.sumas[i], self._texto_suma(i, suma_i)))
        escena.play(*anims, run_time=tiempo)


# --------------------------------------------------------------------------- #


class ProblemaM(Scene):
    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.mostrar_arbol_real()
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

    def mostrar_arbol_real(self) -> None:
        """El arbol de verdad: las cuatro cosas que guarda cada posicion.

        Un arbol de 8 hojas (M1.in) no le entra en pantalla, legible, a los
        cuatro campos de cada nodo a la vez; este ejemplo achica a 3 barriles
        (+piso) para que cap, suma y los dos lazy independientes se vean
        claros. Las 4 operaciones son las que corre _verificar_arbol_real
        contra M/solucion.py: ningun numero de aca se inventa.
        """
        from M.solucion import PISO

        cabecera = subtitulo(
            "El arbol de verdad: cuatro campos por posicion.", tam=27
        ).to_edge(UP, buff=0.55)
        self.play(Write(cabecera), run_time=1.0)

        arbol = ArbolSegmentos(
            [PISO, *CAPACIDADES_ARBOL],
            NOMBRES_HOJAS_ARBOL,
            ancho=7.8,
            alto=2.6,
            tam=15,
            ancho_nodo=2.05,
            alto_nodo=1.0,
        )
        arbol.move_to([0, 0.75, 0])
        self.play(FadeIn(arbol, lag_ratio=0.02), run_time=1.0)
        self.wait(0.3)

        # ---------------------------------------------------------------- #
        # Tour: que es cada fila, antes de arrancar con operaciones reales.
        # ---------------------------------------------------------------- #
        texto_tour = (
            "cada nodo tiene: arriba, la capacidad de su bloque (fija de por vida); "
            "al medio, en los nodos internos, la suma ya confirmada (en una hoja "
            "siempre es 0: no tiene hijos a quien devolverle una marca); abajo, el "
            "total real. Aparte, dos carteles perezosos que pueden convivir: +V si "
            "hay litros por absorber, vaciar si hay que tirar todo -- y vaciar "
            "SIEMPRE pisa lo que hubiera abajo, nunca se resta."
        )
        pie_tour = bloque(texto_tour, tam=19, color=TINTA).to_edge(DOWN, buff=0.95)
        self.play(FadeIn(pie_tour, shift=UP * 0.15), run_time=0.7)
        arbol.resaltar(self, [2], tiempo=0.7)
        self.wait(tiempo_de_lectura(texto_tour))
        self.play(FadeOut(pie_tour), run_time=0.4)

        # ---------------------------------------------------------------- #
        # Op 1: depositar(2, 8). b2 (cap 6) se llena hasta el tope en su
        # propia hoja; lo que sobra marca de una el bloque piso+b1 entero.
        # ---------------------------------------------------------------- #
        texto1 = (
            "depositar(2, 8): b2 (cap 6) se llena hasta su propio tope, en su "
            "propia hoja -- litros de mas no entran ahi. Los litros que sobran "
            "(8 - 6 = 2) marcan de una el bloque piso+b1 entero, sin bajar mas."
        )
        pie1 = bloque(texto1, tam=19, color=TINTA).to_edge(DOWN, buff=0.95)
        self.play(FadeIn(pie1, shift=UP * 0.15), run_time=0.6)
        arbol.resaltar(self, [6])
        arbol.aplicar_llenar(self, 6, 6, "+6")
        arbol.actualizar_bottom_up(self, 3, 6)
        arbol.resaltar(self, [2])
        arbol.aplicar_llenar(self, 2, 2, "+2")
        arbol.actualizar_bottom_up(self, 1, 8)
        self.wait(tiempo_de_lectura(texto1))
        self.play(FadeOut(pie1), run_time=0.4)

        # ---------------------------------------------------------------- #
        # Op 2: depositar(1, 3). El bloque piso+b1 ya tenia un +2 pendiente:
        # el lazy se COMPONE (se suma), no se reemplaza.
        # ---------------------------------------------------------------- #
        texto2 = (
            "depositar(1, 3): el bloque piso+b1 ya tenia un +2 pendiente; el "
            "nuevo lazy se COMPONE arriba (2 + 3 = 5), no lo pisa -- lz_llenar "
            "se va sumando."
        )
        pie2 = bloque(texto2, tam=19, color=TINTA).to_edge(DOWN, buff=0.95)
        self.play(FadeIn(pie2, shift=UP * 0.15), run_time=0.6)
        arbol.resaltar(self, [2])
        arbol.aplicar_llenar(self, 2, 5, "+5")
        arbol.actualizar_bottom_up(self, 1, 11)
        self.wait(tiempo_de_lectura(texto2))
        self.play(FadeOut(pie2), run_time=0.4)

        # ---------------------------------------------------------------- #
        # Op 3: tomar(1, 3) = 10. El rango cubre b2+b3 ENTERO: nodo3 se vacia
        # de una, en O(1), sin bajar -- su suma vieja (6) queda tachada pero
        # legible. El bloque piso+b1 en cambio hay que bajarlo si o si.
        # ---------------------------------------------------------------- #
        texto3 = (
            "tomar(1, 3) = 10: el rango cubre b2+b3 entero, asi que nodo3 se "
            "vacia DE UNA en O(1), sin bajar nada -- su suma vieja (6) se "
            "tacha pero queda legible, ya no cuenta. El bloque piso+b1 si hay "
            "que bajarlo: +5 va primero al hijo de la cumbre (b1, hasta su "
            "cap 4), el resto (1) al piso; y el vaciar tapa ese +4 recien "
            "asentado en b1."
        )
        pie3 = bloque(texto3, tam=19, color=TINTA).to_edge(DOWN, buff=0.95)
        self.play(FadeIn(pie3, shift=UP * 0.15), run_time=0.6)
        arbol.resaltar(self, [3])
        arbol.aplicar_borrar(self, 3)
        arbol.resaltar(self, [2])
        arbol.bajar_lazy(self, 2, {5: (4, "+4"), 4: (1, "+1")}, suma_i=5)
        arbol.resaltar(self, [5])
        arbol.aplicar_borrar(self, 5)
        arbol.actualizar_bottom_up(self, 2, 1)
        arbol.actualizar_bottom_up(self, 1, 1)
        self.wait(tiempo_de_lectura(texto3))
        self.play(FadeOut(pie3), run_time=0.4)

        # ---------------------------------------------------------------- #
        # Op 4: depositar(2, 3). nodo3 todavia tenia el vaciar prendido: hay
        # que bajarlo antes de poder entrar a b2. En b2 ese vaciar pisa el +6
        # que llevaba colgado hace rato; recien ahi el +3 nuevo se compone
        # ENCIMA del vaciar de b2, sin apagarlo -- las dos marcas conviven.
        # ---------------------------------------------------------------- #
        texto4 = (
            "depositar(2, 3): nodo3 todavia tenia el vaciar prendido -- hay "
            "que bajarlo antes de entrar. Baja a sus dos hijos: en b2 ese "
            "vaciar PISA el +6 que llevaba colgado hace rato, sin bajarse, "
            "desde la primera operacion. Recien ahi el +3 nuevo se COMPONE "
            "encima del vaciar de b2, sin apagarlo -- las dos conviven."
        )
        pie4 = bloque(texto4, tam=19, color=TINTA).to_edge(DOWN, buff=0.95)
        self.play(FadeIn(pie4, shift=UP * 0.15), run_time=0.6)
        arbol.resaltar(self, [3])
        arbol.bajar_lazy(self, 3, hijos_vaciar=[6, 7], suma_i=0)
        arbol.resaltar(self, [6])
        arbol.aplicar_llenar(self, 6, 3, "+3")
        arbol.actualizar_bottom_up(self, 3, 3)
        arbol.actualizar_bottom_up(self, 1, 4)
        self.wait(tiempo_de_lectura(texto4))
        self.play(FadeOut(pie4), run_time=0.4)

        texto_cierre = (
            "cuatro campos por posicion: cap fija, suma confirmada (0 en las "
            "hojas), y dos lazy que se componen distinto -- llenar se suma, "
            "borrar reemplaza y tacha la suma vieja sin taparla."
        )
        cierre = bloque(texto_cierre, tam=20, color=DESTACADO).to_edge(DOWN, buff=0.95)
        self.play(FadeIn(cierre, shift=UP * 0.15), run_time=0.8)
        self.wait(tiempo_de_lectura(texto_cierre))
        self.play(
            FadeOut(cierre),
            FadeOut(cabecera),
            FadeOut(arbol),
            run_time=0.7,
        )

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
