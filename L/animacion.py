"""Animacion del Problema L - "Llenando el album" (TAP 2026).

Render:
    uv run manim render -qh L/animacion.py ProblemaL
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
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    LaggedStart,
    ManimColor,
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
    cruz,
    desvanecer_todo,
    portada,
    subtitulo,
    tiempo_de_lectura,
    tilde_ok,
    titulo,
)

configurar()

FONDO_CELDA = ManimColor("#141922")

CODIGO = """def alcance(x, adelante):
    i = 0 if adelante else n - 1
    while x < m and 0 <= i < n:
        if not en[x]:
            x += 1; continue
        j = elegir(en[x], i, adelante)
        if j is None: return x
        i = j + 1 if adelante else j - 1
        x += 1
    return x

x, packs = 0, 0
while x < m:
    while x < m and not en[x]: x += 1
    if x == m: break
    packs += 1
    x = max(alcance(x, True), alcance(x, False))
print(distintos, packs)"""

# Indices (0-based) de las lineas del panel de codigo.
L_DEF = 0
L_I_INICIAL = 1
L_WHILE = 2
L_VACIO = 3
L_SALTAR = 4
L_ELEGIR = 5
L_FALLA = 6
L_AVANZA_I = 7
L_AVANZA_X = 8
L_RETORNA = 9
L_INIT = 11
L_BUCLE = 12
L_SALTAR_VACIOS = 13
L_FIN = 14
L_PACKS = 15
L_MAX = 16
L_IMPRIMIR = 17

# Codigo real de elegir (_elegir en L/solucion.py), sin el guion bajo -para
# que coincida con el nombre que usa CODIGO- y sin anotaciones de tipo. Panel
# aparte y chico: si se metiera aca adentro correria todos los indices L_*.
# Mismo cuerpo que `_elegir` en solucion.py; el parametro se llama `pos` y no
# `posiciones` solo para que la linea del ternario entre: con 58 caracteres el
# `scale_to_fit_width` del panel achicaba la fuente hasta hacerla ilegible.
CODIGO_ELEGIR = """def elegir(pos, i, adelante):
    if adelante:
        j = bisect_left(pos, i)
        return pos[j] if j < len(pos) else None
    j = bisect_right(pos, i) - 1
    return pos[j] if j >= 0 else None"""

EL_IF_ADELANTE = 1
EL_BISECT_LEFT = 2
EL_RETURN_ADELANTE = 3
EL_BISECT_RIGHT = 4
EL_RETURN_ATRAS = 5

# (archivo, n, m, pack, salida esperada, se anima paso a paso)
CASOS = [
    ("L1.in", 6, 10, [2, 8, 4, 7, 5, 4], "5 2", True),
    ("L2.in", 3, 3, [3, 2, 1], "3 1", True),
    ("L3.in", 1, 9, [9], "1 1", False),
]

# Enunciado tal cual aparece en el cuaderno de problemas, para quien quiera
# leerlo antes de que empecemos a explicarlo.
ENUNCIADO = [
    (
        None,
        "Lautaro tiene un album de figuritas. El album tiene M huecos para pegar "
        "figuritas, todos en una hilera. Los huecos estan numerados de 1 a M de "
        "izquierda a derecha. Sobre el i-esimo hueco solo puede pegarse la figurita "
        "con el numero i. Lamentablemente, el album que compro tiene una restriccion "
        "muy fuerte para su llenado: solo se puede poner una figurita si esta mas a la "
        "derecha que todas las figuritas ya puestas.",
    ),
    (
        None,
        "Lautaro compra packs de figuritas de a uno. Cada vez que compra un pack, mira "
        "las figuritas del pack en orden y por cada una decide si pegarla en el album o "
        "destruirla para siempre, respetando siempre la condicion de llenado. Lautaro "
        "nunca compra un nuevo pack hasta que no haya pegado o destruido todas las "
        "figuritas que tenia del pack anterior.",
    ),
    (
        None,
        "El kiosco de la esquina solo vende un tipo de pack, que trae siempre las mismas "
        "figuritas en el mismo orden. Para completar el album mas rapido, Lautaro puede "
        "dar vuelta algunos packs antes de abrirlos, y asi dar vuelta el orden en el que "
        "mira las figuritas de esos packs. Tenes que decirle cual es la mayor cantidad de "
        "figuritas que puede pegar, y cual es la minima cantidad de packs que tiene que "
        "comprar para pegar esa cantidad.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "La primera linea contiene dos enteros N y M (1 <= N, M <= 2 · 10^5), la cantidad "
        "de figuritas que contiene cada pack y la cantidad de huecos en el album. La "
        "segunda linea contiene N enteros A1, ..., AN (1 <= Ai <= M). La i-esima figurita "
        "del pack solo puede pegarse en el Ai-esimo hueco del album.",
    ),
    (
        "Salida",
        "Una linea con dos enteros: la mayor cantidad de figuritas que se pueden pegar en "
        "el album, y la minima cantidad de packs que Lautaro tiene que comprar para "
        "hacerlo.",
    ),
]

EJEMPLOS_ENUNCIADO = [
    ("6 10 / 2 8 4 7 5 4", "5 2"),
    ("3 3 / 3 2 1", "3 1"),
]


# --------------------------------------------------------------------------- #
# Helpers de dibujo (locales: no tocamos comun/estilo.py)
# --------------------------------------------------------------------------- #


class Album(VGroup):
    """La hilera de huecos del album; los huecos alcanzables van resaltados."""

    def __init__(self, m: int, objetivos: set[int], celda: float = 0.5):
        super().__init__()
        self.m = m
        self.celda = celda
        self.base: list[ManimColor] = []
        self.casillas = VGroup()
        for v in range(1, m + 1):
            objetivo = v in objetivos
            color = ACENTO_2 if objetivo else TENUE
            self.base.append(color)
            self.casillas.add(
                Rectangle(
                    width=celda,
                    height=celda,
                    stroke_color=color,
                    stroke_width=3 if objetivo else 1.5,
                    fill_color=FONDO_CELDA,
                    fill_opacity=1.0,
                )
            )
        self.casillas.arrange(RIGHT, buff=celda * 0.16)

        self.numeros = VGroup()
        for v, casilla in enumerate(self.casillas, start=1):
            numero = Text(
                str(v), font=FUENTE_MONO, color=TENUE, font_size=max(11, celda * 34)
            )
            numero.next_to(casilla, UP, buff=celda * 0.22)
            self.numeros.add(numero)

        self.pegadas = VGroup()
        self.add(self.casillas, self.numeros, self.pegadas)
        self.foco: int | None = None

    def casilla(self, v: int) -> Rectangle:
        return self.casillas[v - 1]

    def punto_de(self, v: int):
        return self.casilla(v).get_bottom()

    def centro_de(self, v: int):
        return self.casilla(v).get_center()

    def figurita(self, v: int, color) -> Rectangle:
        fig = Rectangle(
            width=self.celda * 0.72,
            height=self.celda * 0.72,
            stroke_width=0,
            fill_color=color,
            fill_opacity=0.95,
        )
        fig.round_corners(self.celda * 0.1)
        fig.move_to(self.centro_de(v))
        self.pegadas.add(fig)
        return fig

    def enfocar(self, escena: Scene, v: int | None, tiempo: float = 0.3) -> None:
        anims = []
        if self.foco is not None and self.foco != v:
            anims.append(
                self.casilla(self.foco).animate.set_stroke(
                    self.base[self.foco - 1], width=3
                )
            )
        if v is not None and 1 <= v <= self.m and v != self.foco:
            anims.append(self.casilla(v).animate.set_stroke(DESTACADO, width=5))
        if anims:
            escena.play(*anims, run_time=tiempo)
        self.foco = v if v is not None and 1 <= v <= self.m else None


class Pack(VGroup):
    """El pack de figuritas: una fila de valores con su posicion debajo."""

    def __init__(self, valores: list[int], celda: float = 0.62):
        super().__init__()
        self.valores_num = list(valores)
        self.celda = celda
        self.casillas = VGroup()
        for _ in valores:
            self.casillas.add(
                Rectangle(
                    width=celda,
                    height=celda,
                    stroke_color=TENUE,
                    stroke_width=2,
                    fill_color=FONDO_CELDA,
                    fill_opacity=1.0,
                )
            )
        self.casillas.arrange(RIGHT, buff=celda * 0.14)

        self.textos = VGroup()
        self.indices = VGroup()
        for k, (casilla, v) in enumerate(zip(self.casillas, valores)):
            texto = Text(str(v), font=FUENTE_MONO, color=TINTA, font_size=celda * 44)
            texto.move_to(casilla)
            self.textos.add(texto)
            idx = Text(
                str(k), font=FUENTE_MONO, color=TENUE, font_size=max(11, celda * 26)
            )
            idx.next_to(casilla, DOWN, buff=celda * 0.2)
            self.indices.add(idx)
        self.add(self.casillas, self.textos, self.indices)

    def punto_de(self, k: int):
        return self.casillas[k].get_top()

    def centro_de(self, k: int):
        return self.casillas[k].get_center()

    def apagados(self, usados) -> list:
        """Animaciones que apagan las posiciones ya miradas del pack."""
        anims = []
        for k in usados:
            if 0 <= k < len(self.casillas):
                anims.append(self.casillas[k].animate.set_stroke(opacity=0.2))
                anims.append(self.textos[k].animate.set_opacity(0.25))
        return anims

    def reiniciar(self, escena: Scene, tiempo: float = 0.3) -> None:
        escena.play(
            self.casillas.animate.set_stroke(TENUE, width=2, opacity=1.0),
            self.textos.animate.set_opacity(1.0),
            run_time=tiempo,
        )

    def flecha_lectura(self, adelante: bool, y: float | None = None) -> VGroup:
        izq = self.casillas.get_left()[0] - self.celda * 0.25
        der = self.casillas.get_right()[0] + self.celda * 0.25
        if y is None:
            y = self.indices.get_bottom()[1] - self.celda * 0.45
        desde, hasta = (izq, der) if adelante else (der, izq)
        flecha = Arrow(
            [desde, y, 0],
            [hasta, y, 0],
            buff=0,
            stroke_width=3,
            color=DESTACADO if adelante else ACENTO,
            max_tip_length_to_length_ratio=0.08,
        )
        rotulo = Text(
            "lo mira en orden" if adelante else "lo da vuelta",
            font=FUENTE_TEXTO,
            color=DESTACADO if adelante else ACENTO,
            font_size=20,
        )
        rotulo.next_to(flecha, DOWN, buff=0.12)
        return VGroup(flecha, rotulo)


# --------------------------------------------------------------------------- #
# La traza que sigue la animacion (misma logica que L/solucion.py)
# --------------------------------------------------------------------------- #


def _elegir(posiciones: list[int], i: int, adelante: bool) -> int | None:
    if adelante:
        candidatos = [p for p in posiciones if p >= i]
        return candidatos[0] if candidatos else None
    candidatos = [p for p in posiciones if p <= i]
    return candidatos[-1] if candidatos else None


def traza(n: int, m: int, a: list[int]):
    """Devuelve (distintos, packs) con el detalle de cada pack para animarlo."""
    huecos = m + 1
    en: list[list[int]] = [[] for _ in range(huecos)]
    for posicion, valor in enumerate(a):
        en[valor].append(posicion)
    distintos = sum(1 for posiciones in en if posiciones)

    def alcance(x: int, adelante: bool):
        pasos: list[tuple[int, int | None]] = []
        i = 0 if adelante else n - 1
        while x < huecos and 0 <= i < n:
            if not en[x]:
                x += 1
                continue
            j = _elegir(en[x], i, adelante)
            if j is None:
                pasos.append((x, None))
                return x, pasos
            pasos.append((x, j))
            i = j + 1 if adelante else j - 1
            x += 1
        return x, pasos

    packs = []
    x = 0
    while x < huecos:
        while x < huecos and not en[x]:
            x += 1
        if x == huecos:
            break
        fin_ad, pasos_ad = alcance(x, True)
        fin_at, pasos_at = alcance(x, False)
        packs.append(
            {
                "desde": x,
                "adelante": (fin_ad, pasos_ad),
                "atras": (fin_at, pasos_at),
                "gana_adelante": fin_ad >= fin_at,
                "huecos": huecos,
            }
        )
        x = max(fin_ad, fin_at)
    return distintos, packs


# --------------------------------------------------------------------------- #


class ProblemaL(Scene):
    # Anclas del tablero (mitad derecha de la pantalla).
    X_DER = 3.6
    Y_ALBUM = 2.78
    Y_PACK = 1.52
    Y_FLECHA = 0.80
    Y_MENSAJE = 0.05

    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.explicar_elegir()
        self.armar_tablero()
        for archivo, n, m, a, esperado, detalle in CASOS:
            self.correr_caso(archivo, n, m, a, esperado, detalle)
        self.cerrar()

    # ------------------------------------------------------------------ #

    def presentar(self) -> None:
        placa = portada(
            "L",
            "Llenando el album",
            "goloso: con cada pack, avanzar lo maximo de las dos lecturas",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=0.9)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema L - Llenando el album", ENUNCIADO)
        # El relato es largo: se deja menos que el tiempo de lectura completo
        # porque para eso esta la pista de pausar al pie.
        relato.mostrar(self, espera=19.0)

        # Se compone la pagina entera y se escala una sola vez, para que toda la
        # tipografia quede consistente.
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
        self.wait(min(10.0, tiempo_de_lectura(formato.texto_plano)))
        self.play(FadeOut(pagina), run_time=0.6)

    # ------------------------------------------------------------------ #

    def explicar_idea(self) -> None:
        muestra = [2, 8, 4, 7, 5, 4]
        objetivos = set(muestra)

        cabeza = subtitulo(
            "El album se llena de izquierda a derecha, y nunca se puede volver atras.",
            tam=28,
        ).to_edge(UP, buff=0.55)
        self.play(Write(cabeza), run_time=1.1)

        album = Album(10, objetivos, celda=0.5).move_to([0.55, 1.5, 0])
        rot_album = subtitulo("album", tam=22).next_to(album.casillas, LEFT, buff=0.45)
        pack = Pack(muestra, celda=0.62).move_to([0.55, -1.0, 0])
        rot_pack = subtitulo("pack", tam=22).next_to(pack.casillas, LEFT, buff=0.45)

        self.play(
            Create(album.casillas),
            FadeIn(album.numeros, lag_ratio=0.05),
            FadeIn(rot_album),
            run_time=1.0,
        )
        self.play(
            Create(pack.casillas),
            FadeIn(pack.textos, lag_ratio=0.05),
            FadeIn(pack.indices, lag_ratio=0.05),
            FadeIn(rot_pack),
            run_time=1.0,
        )
        self.wait(0.4)

        # --- Observacion 1: la primera respuesta es "valores distintos". ---
        nota1 = subtitulo(
            "Los huecos que se pueden llenar son los valores del pack, sin repetir.",
            tam=26,
        ).move_to([0.0, -2.55, 0])
        self.play(FadeIn(nota1, shift=UP * 0.15), run_time=0.7)
        equis = cruz(NEGATIVO, tam=0.16, grosor=5).move_to(pack.centro_de(5))
        self.play(
            *[
                album.casilla(v).animate.set_stroke(ACENTO_2, width=5)
                for v in sorted(objetivos)
            ],
            run_time=0.8,
        )
        self.play(Create(equis), run_time=0.5)
        cuenta = Text(
            "5 figuritas, pase lo que pase",
            font=FUENTE_TEXTO,
            color=POSITIVO,
            font_size=28,
        ).move_to([0.0, -3.15, 0])
        self.play(FadeIn(cuenta, shift=UP * 0.15), run_time=0.7)
        self.wait(1.0)
        self.play(FadeOut(nota1), FadeOut(cuenta), FadeOut(equis), run_time=0.5)

        # --- Observacion 2: dentro de un pack, las flechas no se cruzan. ---
        nota2 = subtitulo(
            "Con un pack solo: los huecos suben, y las posiciones tambien.",
            tam=26,
        ).move_to([0.0, -2.55, 0])
        self.play(FadeIn(nota2, shift=UP * 0.15), run_time=0.7)
        lectura = pack.flecha_lectura(True)
        self.play(Create(lectura[0]), FadeIn(lectura[1]), run_time=0.7)

        flechas = VGroup()
        for k, v in [(0, 2), (2, 4), (4, 5)]:
            flecha = Arrow(
                pack.punto_de(k),
                album.punto_de(v),
                buff=0.08,
                stroke_width=3.5,
                color=POSITIVO,
                max_tip_length_to_length_ratio=0.1,
            )
            flechas.add(flecha)
            self.play(
                Create(flecha),
                GrowFromCenter(album.figurita(v, POSITIVO)),
                *pack.apagados(range(0, k + 1)),
                run_time=0.5,
            )
        sin_cruces = Text(
            "ninguna flecha cruza a la otra",
            font=FUENTE_TEXTO,
            color=POSITIVO,
            font_size=26,
        ).move_to([0.0, -3.15, 0])
        self.play(FadeIn(sin_cruces, shift=UP * 0.15), run_time=0.6)
        self.wait(0.6)

        # El 7 esta a la izquierda del 5: la flecha se cruzaria.
        mala = Arrow(
            pack.punto_de(3),
            album.punto_de(7),
            buff=0.08,
            stroke_width=3.5,
            color=NEGATIVO,
            max_tip_length_to_length_ratio=0.1,
        )
        self.play(Create(mala), run_time=0.6)
        equis2 = cruz(NEGATIVO, tam=0.28, grosor=7).move_to(mala.get_center())
        self.play(Create(equis2), run_time=0.5)
        falla = Text(
            "el 7 quedo atras: este pack se termina aca",
            font=FUENTE_TEXTO,
            color=NEGATIVO,
            font_size=26,
        ).move_to([0.0, -3.15, 0])
        self.play(FadeOut(sin_cruces), FadeIn(falla, shift=UP * 0.15), run_time=0.6)
        self.wait(1.0)
        self.play(
            FadeOut(mala),
            FadeOut(equis2),
            FadeOut(falla),
            FadeOut(nota2),
            FadeOut(flechas),
            FadeOut(lectura),
            run_time=0.6,
        )
        pack.reiniciar(self)

        # --- Observacion 3: el pack se puede dar vuelta. ---
        nota3 = subtitulo(
            "Pero el pack siguiente se puede dar vuelta, y ahi el 7 queda antes que el 8.",
            tam=26,
        ).move_to([0.0, -2.55, 0])
        self.play(FadeIn(nota3, shift=UP * 0.15), run_time=0.7)
        lectura2 = pack.flecha_lectura(False)
        self.play(Create(lectura2[0]), FadeIn(lectura2[1]), run_time=0.7)
        buenas = VGroup()
        for k, v in [(3, 7), (1, 8)]:
            flecha = Arrow(
                pack.punto_de(k),
                album.punto_de(v),
                buff=0.08,
                stroke_width=3.5,
                color=ACENTO,
                max_tip_length_to_length_ratio=0.1,
            )
            buenas.add(flecha)
            self.play(
                Create(flecha),
                GrowFromCenter(album.figurita(v, ACENTO)),
                *pack.apagados(range(k, len(muestra))),
                run_time=0.55,
            )
        lleno = Text(
            "album completo con 2 packs",
            font=FUENTE_TEXTO,
            color=ACENTO,
            font_size=28,
        ).move_to([0.0, -3.15, 0])
        self.play(FadeIn(lleno, shift=UP * 0.15), run_time=0.6)
        self.wait(1.1)

        desvanecer_todo(self)

        moraleja = VGroup(
            subtitulo("Cada pack cubre un tramo seguido de la lista de huecos.", tam=30),
            subtitulo("Entonces alcanza con ser goloso:", tam=30),
            Text(
                "probar las dos lecturas y quedarse con la que llegue mas lejos",
                font=FUENTE_MONO,
                color=DESTACADO,
                font_size=28,
            ),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(moraleja[0], shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(moraleja[1], shift=UP * 0.2), run_time=0.6)
        self.play(Write(moraleja[2]), run_time=1.2)
        self.wait(1.1)
        self.play(FadeOut(moraleja), run_time=0.6)

    # ------------------------------------------------------------------ #

    def explicar_elegir(self) -> None:
        """Aparte, antes del panel de codigo: que hace elegir(en[x], i, adelante).

        El panel llama a esta funcion pero nunca la define, y es justo donde
        vive la busqueda binaria (de ahi sale el log N de la complejidad), asi
        que conviene dejarla clara mientras todavia no hay codigo en pantalla.
        """
        muestra = [2, 8, 4, 7, 5, 4]  # el mismo pack de explicar_idea

        cabeza = subtitulo(
            "Antes de ver el codigo: que hace elegir(en[x], i, adelante)?",
            tam=27,
        ).to_edge(UP, buff=0.5)
        self.play(Write(cabeza), run_time=1.0)

        pack = Pack(muestra, celda=0.62).move_to([0.0, 1.2, 0])
        self.play(
            Create(pack.casillas),
            FadeIn(pack.textos, lag_ratio=0.05),
            FadeIn(pack.indices, lag_ratio=0.05),
            run_time=0.9,
        )

        def marcar_i(k: int, color) -> Text:
            self.play(pack.indices[k].animate.set_color(color), run_time=0.25)
            etiqueta = Text("i", font=FUENTE_MONO, color=color, font_size=18)
            etiqueta.next_to(pack.indices[k], DOWN, buff=0.1)
            self.play(FadeIn(etiqueta, shift=UP * 0.08), run_time=0.25)
            return etiqueta

        def desmarcar_i(k: int, etiqueta: Text) -> None:
            self.play(
                FadeOut(etiqueta),
                pack.indices[k].animate.set_color(TENUE),
                run_time=0.25,
            )

        # --- 1) en[x] es la lista ordenada de posiciones de esa figurita. ---
        linea = subtitulo(
            "en[4]: las posiciones donde aparece la figurita 4 en el pack",
            tam=25,
        ).move_to([0.0, 2.45, 0])
        self.play(FadeIn(linea, shift=UP * 0.15), run_time=0.6)
        otras = [k for k, v in enumerate(muestra) if v != 4]
        self.play(
            *pack.apagados(otras),
            pack.casillas[2].animate.set_stroke(ACENTO_2, width=4),
            pack.casillas[5].animate.set_stroke(ACENTO_2, width=4),
            run_time=0.6,
        )
        formula = Text(
            "en[4] = [2, 5], ya ordenadas: se leen en el orden del pack",
            font=FUENTE_MONO,
            color=TENUE,
            font_size=22,
        ).move_to([0.0, -0.7, 0])
        self.play(FadeIn(formula, shift=UP * 0.1), run_time=0.6)
        self.wait(2.0)  # ya se ve en las celdas: no hace falta el piso de lectura
        self.play(FadeOut(formula), run_time=0.4)

        # --- el codigo real de elegir aparece ahora, al lado del pack, y lo
        # acompana en los tres casos que siguen: cada linea se resalta a la
        # par de lo que ya se muestra dibujado, no queda como lamina muerta.
        panel = PanelCodigo(CODIGO_ELEGIR, ancho=6.0, tam_fuente=18)
        panel.to_edge(RIGHT, buff=0.6).shift(UP * 0.9)
        self.play(
            pack.animate.shift(LEFT * 2.6),
            FadeIn(panel.codigo, shift=RIGHT * 0.3),
            run_time=0.6,
        )

        # --- 2) hacia adelante: la primera posicion >= i. ---
        self.play(FadeOut(linea), run_time=0.3)
        linea = subtitulo(
            "hacia adelante, elegir busca la primera posicion >= i",
            tam=25,
        ).move_to([0.0, 2.45, 0])
        self.play(FadeIn(linea, shift=UP * 0.15), run_time=0.6)
        panel.ir_a(self, EL_IF_ADELANTE, tiempo=0.3)
        etiqueta_i = marcar_i(1, DESTACADO)
        panel.ir_a(self, EL_BISECT_LEFT, tiempo=0.3)
        self.play(pack.casillas[2].animate.set_stroke(POSITIVO, width=5), run_time=0.4)
        panel.ir_a(self, EL_RETURN_ADELANTE, tiempo=0.3)
        tilde = tilde_ok().scale(0.8).next_to(pack.casillas[2], UP, buff=0.15)
        self.play(Create(tilde), run_time=0.4)
        resultado = Text(
            "elegir(en[4], i=1, adelante) = 2",
            font=FUENTE_MONO,
            color=POSITIVO,
            font_size=22,
        ).move_to([0.0, -0.7, 0])
        self.play(FadeIn(resultado, shift=UP * 0.1), run_time=0.5)
        self.wait(tiempo_de_lectura(resultado.text))
        self.play(FadeOut(resultado), FadeOut(tilde), run_time=0.4)
        desmarcar_i(1, etiqueta_i)
        self.play(pack.casillas[2].animate.set_stroke(ACENTO_2, width=4), run_time=0.3)

        # --- 3) dado vuelta: la ultima posicion <= i (mismo en[4]). ---
        self.play(FadeOut(linea), run_time=0.3)
        linea = subtitulo(
            "dado vuelta, elegir busca la ultima posicion <= i",
            tam=25,
        ).move_to([0.0, 2.45, 0])
        self.play(FadeIn(linea, shift=UP * 0.15), run_time=0.6)
        panel.ir_a(self, EL_BISECT_RIGHT, tiempo=0.3)
        etiqueta_i = marcar_i(5, ACENTO)
        self.play(pack.casillas[5].animate.set_stroke(POSITIVO, width=5), run_time=0.4)
        panel.ir_a(self, EL_RETURN_ATRAS, tiempo=0.3)
        tilde = tilde_ok().scale(0.8).next_to(pack.casillas[5], UP, buff=0.15)
        self.play(Create(tilde), run_time=0.4)
        resultado = Text(
            "elegir(en[4], i=5, atras) = 5",
            font=FUENTE_MONO,
            color=POSITIVO,
            font_size=22,
        ).move_to([0.0, -0.7, 0])
        self.play(FadeIn(resultado, shift=UP * 0.1), run_time=0.5)
        self.wait(tiempo_de_lectura(resultado.text))
        self.play(FadeOut(resultado), FadeOut(tilde), run_time=0.4)
        desmarcar_i(5, etiqueta_i)
        pack.reiniciar(self, tiempo=0.3)

        # --- 4) si no queda ninguna, elegir devuelve None y el pack se corta. ---
        self.play(FadeOut(linea), run_time=0.3)
        linea = subtitulo(
            "si no queda ninguna, elegir devuelve None: el pack se corta ahi",
            tam=25,
        ).move_to([0.0, 2.45, 0])
        self.play(FadeIn(linea, shift=UP * 0.15), run_time=0.6)
        panel.ir_a(self, EL_IF_ADELANTE, tiempo=0.3)
        otras7 = [k for k, v in enumerate(muestra) if v != 7]
        self.play(
            *pack.apagados(otras7),
            pack.casillas[3].animate.set_stroke(ACENTO_2, width=4),
            run_time=0.5,
        )
        panel.ir_a(self, EL_BISECT_LEFT, tiempo=0.3)
        etiqueta_i = marcar_i(5, DESTACADO)
        equis = cruz(NEGATIVO, tam=0.16, grosor=5).move_to(
            pack.casillas[3].get_center() + UP * 0.5
        )
        # misma linea de retorno que en el caso "adelante" de arriba: aca
        # j == len(posiciones), asi que toma la rama que devuelve None.
        panel.ir_a(self, EL_RETURN_ADELANTE, tiempo=0.3)
        self.play(Create(equis), run_time=0.4)
        resultado = Text(
            "elegir(en[7], i=5, adelante) = None",
            font=FUENTE_MONO,
            color=NEGATIVO,
            font_size=22,
        ).move_to([0.0, -0.7, 0])
        self.play(FadeIn(resultado, shift=UP * 0.1), run_time=0.5)
        self.wait(tiempo_de_lectura(resultado.text))

        desvanecer_todo(self)

        cierre = subtitulo(
            "esa busqueda binaria sobre una lista ordenada es el log N de la complejidad",
            tam=27,
        )
        self.play(FadeIn(cierre, shift=UP * 0.2), run_time=0.8)
        self.wait(2.5)  # el codigo ya quedo mostrado linea por linea arriba
        self.play(FadeOut(cierre), run_time=0.6)

    # ------------------------------------------------------------------ #

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.3, tam_fuente=18)
        self.panel.to_edge(LEFT, buff=0.45)
        self.panel.shift(UP * 0.15)
        self.panel.aparecer(self)

        self.vars = PanelVariables(["x", "i", "packs", "distintos"], tam=22)
        self.vars.move_to([self.X_DER, -1.25, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.7)

        self.terminal = Terminal(ancho=5.7, alto=1.55)
        self.terminal.move_to([self.X_DER, -3.05, 0])
        self.terminal.mostrar_marco(self)

        self.mensaje: Text | None = None
        self.album: Album | None = None
        self.pack: Pack | None = None
        self.lectura: VGroup | None = None
        self.wait(0.2)

    # ------------------------------------------------------------------ #
    # Utilitarios del tablero
    # ------------------------------------------------------------------ #

    def decir(self, texto: str, color=TENUE, tam: float = 23) -> None:
        """Una linea de comentario entre el pack y el panel de variables."""
        nuevo = Text(texto, font=FUENTE_TEXTO, color=color, font_size=tam)
        nuevo.move_to([self.X_DER, self.Y_MENSAJE, 0])
        if self.mensaje is None:
            self.play(FadeIn(nuevo, shift=UP * 0.12), run_time=0.35)
        else:
            self.play(
                FadeOut(self.mensaje), FadeIn(nuevo, shift=UP * 0.12), run_time=0.35
            )
        self.mensaje = nuevo

    def borrar_mensaje(self) -> None:
        if self.mensaje is not None:
            self.play(FadeOut(self.mensaje), run_time=0.25)
            self.mensaje = None

    def poner_lectura(self, adelante: bool) -> None:
        nueva = self.pack.flecha_lectura(adelante, y=self.Y_FLECHA)
        if self.lectura is None:
            self.play(Create(nueva[0]), FadeIn(nueva[1]), run_time=0.45)
        else:
            self.play(FadeOut(self.lectura), FadeIn(nueva), run_time=0.35)
        self.lectura = nueva

    def sacar_lectura(self) -> None:
        if self.lectura is not None:
            self.play(FadeOut(self.lectura), run_time=0.25)
            self.lectura = None

    # ------------------------------------------------------------------ #

    def correr_caso(
        self,
        archivo: str,
        n: int,
        m: int,
        a: list[int],
        esperado: str,
        detalle: bool,
    ) -> None:
        distintos, packs = traza(n, m, a)
        salida = f"{distintos} {len(packs)}"
        assert salida == esperado, f"{archivo}: se esperaba {esperado}, salio {salida}"

        rotulo = subtitulo(f"caso {archivo}", tam=24).move_to([self.X_DER, 3.62, 0])
        self.play(FadeIn(rotulo, shift=DOWN * 0.15), run_time=0.45)
        # Primero se limpian las variables del caso anterior y despues se dibuja
        # el album: si no, hay un instante con el tablero nuevo y datos viejos.
        self.panel.ir_a(self, L_INIT)
        self.vars.asignar_muchas(
            self,
            [("x", 0, TINTA), ("i", "-", TINTA), ("packs", 0, TINTA)], tiempo=0.3
        )

        self.terminal.limpiar(self)
        self.terminal.escribir_entrada(self, f"{n} {m} | {' '.join(str(v) for v in a)}")

        celda_album = min(0.56, max(0.30, 4.7 / m))
        celda_pack = min(0.60, max(0.34, 3.4 / n))
        self.album = Album(m, set(a), celda=celda_album)
        self.album.move_to([self.X_DER, self.Y_ALBUM, 0])
        self.pack = Pack(a, celda=celda_pack)
        self.pack.move_to([self.X_DER, self.Y_PACK, 0])
        self.play(
            FadeIn(self.album, shift=DOWN * 0.15),
            FadeIn(self.pack, shift=UP * 0.15),
            run_time=0.7,
        )
        self.vars.asignar(self, "distintos", distintos, color=POSITIVO, tiempo=0.4)

        for numero, pack in enumerate(packs, start=1):
            self.correr_pack(numero, pack, n, detalle)

        self.panel.ir_a(self, L_BUCLE, tiempo=0.3)
        self.panel.ir_a(self, L_IMPRIMIR, tiempo=0.35)
        self.borrar_mensaje()
        self.terminal.escribir_salida(self, salida, color=POSITIVO)
        tilde = tilde_ok()
        tilde.next_to(self.terminal.texto_out, RIGHT, buff=0.6)
        self.play(FadeIn(tilde, scale=1.5), Flash(tilde, color=POSITIVO), run_time=0.7)
        self.wait(0.7)

        self.sacar_lectura()
        self.play(
            FadeOut(rotulo),
            FadeOut(tilde),
            FadeOut(self.album),
            FadeOut(self.pack),
            run_time=0.5,
        )

    def correr_pack(self, numero: int, pack: dict, n: int, detalle: bool) -> None:
        desde = pack["desde"]
        self.panel.ir_a(self, L_SALTAR_VACIOS, tiempo=0.35)
        self.vars.asignar(self, "x", desde, color=DESTACADO, tiempo=0.3)
        self.album.enfocar(self, desde)
        self.panel.ir_a(self, L_PACKS, tiempo=0.3)
        self.vars.asignar(self, "packs", numero, color=DESTACADO, tiempo=0.3)
        self.panel.ir_a(self, L_MAX, tiempo=0.35)

        if detalle:
            for adelante in (True, False):
                fin, pasos = pack["adelante" if adelante else "atras"]
                self.probar_lectura(adelante, fin, pasos, n, pack["huecos"])

        gana = pack["gana_adelante"]
        fin, pasos = pack["adelante" if gana else "atras"]
        if detalle:
            self.decir(
                "gana mirarlo en orden" if gana else "gana darlo vuelta",
                color=DESTACADO if gana else ACENTO,
                tam=25,
            )
        self.poner_lectura(gana)
        pegados = [(x, j) for x, j in pasos if j is not None]
        if pegados:
            figuritas = [self.album.figurita(x, POSITIVO) for x, _ in pegados]
            self.play(
                LaggedStart(*[GrowFromCenter(f) for f in figuritas], lag_ratio=0.25),
                run_time=0.35 + 0.22 * len(figuritas),
            )
        ultimo = pegados[-1][1] if pegados else 0
        self.vars.asignar_muchas(
            self,
            [
                ("x", fin, POSITIVO),
                ("i", ultimo + 1 if gana else ultimo - 1, POSITIVO),
            ],
            tiempo=0.35,
        )
        self.album.enfocar(self, fin if fin < pack["huecos"] else None)
        self.wait(0.35)

    def probar_lectura(
        self,
        adelante: bool,
        fin: int,
        pasos: list[tuple[int, int | None]],
        n: int,
        huecos: int,
    ) -> None:
        """Anima `alcance(x, adelante)`: hasta donde llega el pack asi leido."""
        color = DESTACADO if adelante else ACENTO
        self.poner_lectura(adelante)
        self.panel.ir_a(self, L_I_INICIAL, tiempo=0.3)
        i = 0 if adelante else n - 1
        self.vars.asignar(self, "i", i, color=color, tiempo=0.3)

        tentativas = []
        for x, j in pasos:
            self.album.enfocar(self, x, tiempo=0.2)
            self.panel.ir_a(self, L_ELEGIR, tiempo=0.26)
            if j is None:
                self.panel.ir_a(self, L_FALLA, tiempo=0.26)
                equis = cruz(NEGATIVO, tam=self.album.celda * 0.34, grosor=5)
                equis.move_to(self.album.centro_de(x))
                self.play(Create(equis), run_time=0.35)
                self.decir(f"asi leido llega hasta el hueco {x}", color=NEGATIVO)
                self.wait(0.35)
                self.play(FadeOut(equis), run_time=0.25)
                break
            # Todo lo que quedo entre `i` y `j` se destruye: se apaga.
            comidas = range(i, j + 1) if adelante else range(j, i + 1)
            punto = Dot(radius=0.09, color=color).move_to(self.pack.centro_de(j))
            self.add(punto)
            self.play(
                punto.animate.move_to(self.album.centro_de(x)),
                *self.pack.apagados(comidas),
                run_time=0.45,
            )
            fig = self.album.figurita(x, color)
            fig.set_opacity(0.5)
            self.play(FadeOut(punto, scale=0.4), GrowFromCenter(fig), run_time=0.24)
            tentativas.append(fig)
            i = j + 1 if adelante else j - 1
            self.panel.ir_a(self, L_AVANZA_I, tiempo=0.26)
            self.vars.asignar_muchas(
            self,
                [("i", i, color), ("x", x + 1, color)], tiempo=0.28
            )
        else:
            self.panel.ir_a(self, L_RETORNA, tiempo=0.28)
            self.decir(
                "asi leido completa el album"
                if fin >= huecos
                else f"asi leido llega hasta el hueco {fin}",
                color=color,
            )
            self.wait(0.3)

        if tentativas:
            self.play(*[FadeOut(f) for f in tentativas], run_time=0.3)
            self.album.pegadas.remove(*tentativas)
        self.pack.reiniciar(self, tiempo=0.25)

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("Llenando el album", tam=40),
            subtitulo("Las figuritas son los valores distintos del pack.", tam=28),
            subtitulo(
                "Los packs, un goloso que prueba las dos lecturas y se queda con la mejor.",
                tam=28,
            ),
            subtitulo("3 casos de ejemplo, 3 aciertos.", tam=26),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.0)
        self.play(FadeIn(cierre[2], shift=UP * 0.2), run_time=0.9)
        self.play(FadeIn(cierre[3]), run_time=0.6)
        self.wait(1.6)
        self.play(FadeOut(cierre), run_time=0.8)
