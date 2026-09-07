"""Animacion del Problema C - "Confrontacion numerica" (TAP 2026).

Render:
    uv run manim render -qh C/animacion.py ProblemaC
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from manim import (  # noqa: E402
    DOWN,
    LEFT,
    Line,
    ORIGIN,
    RIGHT,
    UP,
    Arrow,
    Circumscribe,
    Create,
    CurvedArrow,
    FadeIn,
    FadeOut,
    Flash,
    Rectangle,
    RoundedRectangle,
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
    tilde_ok,
    titulo,
)

configurar()

INFINITO = 2_000_000_000

CODIGO = """INFINITO = 2_000_000_000

def resolver(a, b):
    n = len(a)
    techo = [INFINITO] * (n + 1)
    for i in range(n - 1, -1, -1):
        techo[i] = min(techo[i + 1], b[i])
    valor = [0] + a
    mejor = -INFINITO
    for i in range(n + 1):
        mejor = max(mejor, min(valor[i], techo[i]))
    return mejor

n = int(input())
a = list(map(int, input().split()))
b = list(map(int, input().split()))
print(resolver(a, b))"""

# Indices (0-based) de las lineas del panel de codigo.
L_TECHO_BUCLE = 5
L_TECHO_ASIGNA = 6
L_MEJOR_INIT = 8
L_BUCLE_MEJOR = 9
L_MEJOR_ASIGNA = 10
L_RETURN = 11
L_LEER_N = 13
L_LEER_A = 14
L_LEER_B = 15
L_IMPRIMIR = 16

CASOS = [
    ("C1.in", [5, -2, -2, 3], [-1, 10, 4, 8], 4),
    ("C2.in", [-5], [12], 0),
]

# Enunciado tal cual aparece en el cuaderno de problemas, para quien quiera
# leerlo antes de que empecemos a explicarlo.
ENUNCIADO = [
    (
        None,
        "Dos jugadores, Agustin y Brian, juegan un juego por turnos con dos "
        "arreglos de N numeros enteros: Agustin tiene A1, A2, ..., AN y Brian "
        "tiene B1, B2, ..., BN.",
    ),
    (
        None,
        "El estado del juego es un indice actual x y un puntaje s, los dos "
        "arrancan en 0. Se turnan de forma alternada, empezando por Agustin. En "
        "su turno, cada uno puede Pasar (no cambia nada) o Avanzar: elegir un "
        "indice y con x < y <= N; el indice pasa a ser x = y, y el puntaje s se "
        "reemplaza por completo por Ay (si es el turno de Agustin) o By (si es "
        "el turno de Brian).",
    ),
    (
        None,
        "El juego termina apenas los dos jugadores pasan de forma consecutiva.",
    ),
    (
        None,
        "Agustin quiere el puntaje final s lo mas alto posible; Brian lo quiere "
        "lo mas bajo posible. Hay que calcular el valor final de s si los dos "
        "juegan de forma optima.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "La primera linea tiene un entero N (1 <= N <= 100000). La segunda "
        "linea tiene los N enteros del arreglo de Agustin (-1000000000 <= Ai <= "
        "1000000000). La tercera linea tiene los N enteros del arreglo de "
        "Brian, en el mismo rango.",
    ),
    (
        "Salida",
        "Un unico entero: el valor final del puntaje s cuando los dos juegan "
        "de forma optima.",
    ),
]

EJEMPLOS_ENUNCIADO = [("4\n5 -2 -2 3\n-1 10 4 8", "4"), ("1\n-5\n12", "0")]

# Una partida cualquiera, para mostrar por que el juego se reduce a una jugada
# por jugador: (quien, indice al que avanza, puntaje que queda).
JUGADAS_EJEMPLO = [("A", 2, 3), ("B", 3, 7), ("A", 5, 8), ("B", 6, 1)]


class JugadaCarta(VGroup):
    """Una jugada suelta: quien la hizo, a que indice avanzo y como queda s."""

    def __init__(self, nombre: str, indice: int, puntaje: int, color, ancho: float = 2.2):
        super().__init__()
        self.color_base = color
        self.marco = RoundedRectangle(
            width=ancho,
            height=1.5,
            corner_radius=0.12,
            stroke_color=color,
            stroke_width=2.5,
            fill_color=color,
            fill_opacity=0.1,
        )
        self.nombre = Text(
            nombre, font=FUENTE_TEXTO, weight="BOLD", color=color, font_size=19
        )
        self.salto = Text(f"avanza a {indice}", font=FUENTE_MONO, color=TENUE, font_size=15)
        self.puntaje = Text(f"s = {puntaje}", font=FUENTE_MONO, color=TINTA, font_size=21)
        cuerpo = VGroup(self.nombre, self.salto, self.puntaje).arrange(DOWN, buff=0.14)
        cuerpo.move_to(self.marco)
        self.add(self.marco, cuerpo)


class SecuenciaJugadas(VGroup):
    """La tira de jugadas de una partida, con las flechas de turno entre medio.

    Sirve para justificar la reduccion del juego: como cada jugada pisa el
    puntaje entero, de las jugadas de un mismo jugador la unica que puede
    contar es la ultima, y por lo tanto se puede suponer que cada uno juega a
    lo sumo una vez.
    """

    def __init__(
        self,
        jugadas: list[tuple[str, int, int]],
        ancho_carta: float = 2.2,
        separacion: float = 0.6,
    ):
        super().__init__()
        self.cartas = VGroup()
        for quien, indice, puntaje in jugadas:
            color = ACENTO if quien == "A" else ACENTO_2
            nombre = "Agustin" if quien == "A" else "Brian"
            self.cartas.add(JugadaCarta(nombre, indice, puntaje, color, ancho=ancho_carta))
        self.cartas.arrange(RIGHT, buff=separacion)

        self.flechas = VGroup()
        for k in range(len(self.cartas) - 1):
            self.flechas.add(
                Arrow(
                    start=self.cartas[k].get_right(),
                    end=self.cartas[k + 1].get_left(),
                    buff=0.06,
                    stroke_width=3,
                    color=TENUE,
                    max_tip_length_to_length_ratio=0.4,
                )
            )
        self.cruces = VGroup()
        self.add(self.cartas, self.flechas, self.cruces)

    def aparecer(self, escena: Scene, tiempo: float = 0.45) -> None:
        for k, carta in enumerate(self.cartas):
            if k:
                escena.play(FadeIn(self.flechas[k - 1]), run_time=tiempo * 0.45)
            escena.play(FadeIn(carta, shift=UP * 0.15), run_time=tiempo)

    def tachar(self, escena: Scene, indices: list[int], tiempo: float = 0.7) -> None:
        """Marca esas jugadas como pisadas: puntaje tachado y carta apagada."""
        nuevas = VGroup()
        apagar = []
        for k in indices:
            carta = self.cartas[k]
            # Un tachado en lugar de una equis: al costado de la carta no entra
            # (mide 2.2 de ancho) y tocaba la flecha de turno, y encima del
            # numero lo tapaba entero. La linea deja el puntaje legible, que es
            # justamente lo que queremos comparar entre jugadas.
            equis = Line(
                carta.puntaje.get_left() + LEFT * 0.07,
                carta.puntaje.get_right() + RIGHT * 0.07,
            ).set_stroke(NEGATIVO, width=2)
            nuevas.add(equis)
            apagar.append(carta.marco.animate.set_stroke(TENUE, opacity=0.45))
            # El puntaje queda a opacidad plena: el que apaga la carta es el
            # marco, y el numero tachado es lo unico que el espectador tiene
            # que poder seguir leyendo para comparar jugadas.
            apagar.append(carta.nombre.animate.set_opacity(0.45))
        self.cruces.add(*nuevas)
        escena.play(FadeIn(nuevas, scale=1.4), *apagar, run_time=tiempo)

    def destacar(self, escena: Scene, indices: list[int], tiempo: float = 0.5) -> None:
        escena.play(
            *[
                self.cartas[k].marco.animate.set_stroke(DESTACADO, width=4)
                for k in indices
            ],
            run_time=tiempo,
        )

    def flecha_directa(
        self,
        escena: Scene,
        desde: int,
        hasta: int,
        color,
        abajo: bool = False,
        tiempo: float = 0.9,
    ) -> VGroup:
        """Arco que muestra que esa ultima jugada se podia hacer de una."""
        borde_a = self.cartas[desde].get_bottom() if abajo else self.cartas[desde].get_top()
        borde_b = self.cartas[hasta].get_bottom() if abajo else self.cartas[hasta].get_top()
        # Separado del marco: pegado al borde, la punta de la flecha caia
        # adentro de la carta de destino.
        salto = DOWN * 0.2 if abajo else UP * 0.2
        arco = CurvedArrow(
            borde_a + salto,
            borde_b + salto,
            angle=0.9 if abajo else -0.9,
            color=color,
            stroke_width=3,
            tip_length=0.2,
        )
        rotulo = Text("podia ir derecho", font=FUENTE_MONO, color=color, font_size=16)
        rotulo.next_to(arco, DOWN if abajo else UP, buff=0.08)
        escena.play(Create(arco), run_time=tiempo)
        escena.play(FadeIn(rotulo, shift=(DOWN if abajo else UP) * 0.1), run_time=0.4)
        return VGroup(arco, rotulo)


class Confrontacion(VGroup):
    """Fila de posiciones 0..N: arriba lo que gana Agustin si se planta ahi
    (A_i, o 0 en la posicion 0 = nunca jugo); abajo el arreglo de Brian.

    El "techo" (minimo de B por sufijo) se arma barriendo de derecha a
    izquierda, y despues cada posicion i se evalua como min(A_i, techo_i).
    """

    def __init__(self, a: list[int], b: list[int], ancho: float | None = None):
        super().__init__()
        n = len(a)
        self.n = n
        self.a = list(a)
        self.b = list(b)
        self.valor_en = [0] + list(a)
        self.techo: list[int] = []
        self.ancho = ancho if ancho is not None else max(3.0, min(5.6, 1.4 * n))
        paso = self.ancho / n if n else self.ancho

        self.chips_a = VGroup()
        self.etiquetas_pos = VGroup()
        for i in range(n + 1):
            x = -self.ancho / 2 + i * paso
            marco = Rectangle(
                width=paso * 0.72,
                height=0.6,
                stroke_color=ACENTO,
                stroke_width=2,
                fill_color=ACENTO,
                fill_opacity=0.12,
            ).move_to([x, 0.85, 0])
            valor_txt = "0" if i == 0 else str(a[i - 1])
            num = Text(valor_txt, font=FUENTE_MONO, color=TINTA, font_size=19).move_to(marco)
            rotulo = Text(
                "pasar" if i == 0 else f"i={i}",
                font=FUENTE_MONO,
                color=TENUE,
                font_size=13,
            ).next_to(marco, UP, buff=0.08)
            self.chips_a.add(VGroup(marco, num))
            self.etiquetas_pos.add(rotulo)
        self.add(self.chips_a, self.etiquetas_pos)

        self.chips_b = VGroup()
        for i in range(1, n + 1):
            x = -self.ancho / 2 + i * paso
            marco = Rectangle(
                width=paso * 0.72,
                height=0.6,
                stroke_color=ACENTO_2,
                stroke_width=2,
                fill_color=ACENTO_2,
                fill_opacity=0.12,
            ).move_to([x, -0.85, 0])
            num = Text(str(b[i - 1]), font=FUENTE_MONO, color=TINTA, font_size=19).move_to(marco)
            self.chips_b.add(VGroup(marco, num))
        self.add(self.chips_b)

        self.rotulo_a = Text("A", font=FUENTE_MONO, color=ACENTO, font_size=18)
        self.rotulo_a.next_to(self.chips_a, LEFT, buff=0.3)
        self.rotulo_b = Text("B", font=FUENTE_MONO, color=ACENTO_2, font_size=18)
        self.rotulo_b.next_to(self.chips_b, LEFT, buff=0.3)
        self.add(self.rotulo_a, self.rotulo_b)

        self._lider_techo = None
        self._lider_mejor = None

    def mostrar_fila_a(self, escena: Scene, tiempo: float = 0.7) -> None:
        escena.play(
            FadeIn(self.rotulo_a),
            FadeIn(self.chips_a, lag_ratio=0.12),
            FadeIn(self.etiquetas_pos, lag_ratio=0.12),
            run_time=tiempo,
        )

    def mostrar_fila_b(self, escena: Scene, tiempo: float = 0.7) -> None:
        escena.play(
            FadeIn(self.rotulo_b), FadeIn(self.chips_b, lag_ratio=0.12), run_time=tiempo
        )

    def aparecer(self, escena: Scene, tiempo: float = 1.0) -> None:
        self.mostrar_fila_a(escena, tiempo=tiempo * 0.6)
        self.mostrar_fila_b(escena, tiempo=tiempo * 0.6)

    def armar_techo(self, escena: Scene, tiempo: float = 0.5) -> list[int]:
        """Barre B de derecha a izquierda armando el minimo por sufijo."""
        n = self.n
        techo = [INFINITO] * (n + 1)
        etiqueta = Text("techo = inf", font=FUENTE_MONO, color=TENUE, font_size=20)
        etiqueta.next_to(self, DOWN, buff=0.55)
        escena.play(FadeIn(etiqueta), run_time=0.4)
        for i in range(n - 1, -1, -1):
            marco = self.chips_b[i][0]
            record = self.b[i] < techo[i + 1]
            techo[i] = min(techo[i + 1], self.b[i])
            if record:
                animaciones = [marco.animate.set_fill(DESTACADO, opacity=0.35)]
                if self._lider_techo is not None:
                    animaciones.append(
                        self._lider_techo.animate.set_fill(ACENTO_2, opacity=0.12)
                    )
                escena.play(*animaciones, run_time=tiempo)
                self._lider_techo = marco
                nueva = Text(
                    f"techo = {techo[i]}", font=FUENTE_MONO, color=DESTACADO, font_size=20
                ).move_to(etiqueta)
                escena.play(Transform(etiqueta, nueva), run_time=tiempo * 0.7)
        self.techo = techo
        escena.play(FadeOut(etiqueta), run_time=0.3)
        return techo

    def evaluar(self, escena: Scene, i: int, tiempo: float = 0.6) -> int:
        """Muestra min(valor_en[i], techo[i]) sobre el tablero y devuelve el resultado."""
        valor_i = self.valor_en[i]
        techo_i = self.techo[i]
        efectivo = min(valor_i, techo_i)
        techo_str = "inf" if techo_i >= INFINITO else str(techo_i)
        texto = Text(
            f"min({valor_i}, {techo_str}) = {efectivo}",
            font=FUENTE_MONO,
            color=DESTACADO,
            font_size=20,
        )
        texto.next_to(self, UP, buff=0.35)
        escena.play(FadeIn(texto, shift=DOWN * 0.15), run_time=tiempo * 0.6)
        escena.wait(0.2)
        escena.play(FadeOut(texto), run_time=tiempo * 0.4)
        return efectivo

    def marcar_candidato(
        self, escena: Scene, i: int, es_nuevo_mejor: bool, tiempo: float = 0.4
    ) -> None:
        if not es_nuevo_mejor:
            return
        chip = self.chips_a[i][0]
        animaciones = [chip.animate.set_fill(DESTACADO, opacity=0.35)]
        if self._lider_mejor is not None:
            animaciones.append(self._lider_mejor.animate.set_fill(ACENTO, opacity=0.12))
        escena.play(*animaciones, run_time=tiempo)
        self._lider_mejor = chip

    def marcar_ganador(self, escena: Scene) -> None:
        if self._lider_mejor is not None:
            escena.play(Circumscribe(self._lider_mejor, color=POSITIVO), run_time=0.8)


class ProblemaC(Scene):
    def construct(self) -> None:
        self.presentar()
        self.mostrar_enunciado()
        self.explicar_idea()
        self.armar_tablero()
        for archivo, a, b, esperado in CASOS:
            self.correr_caso(archivo, a, b, esperado)
        self.cerrar()

    # ------------------------------------------------------------------ #

    def presentar(self) -> None:
        placa = portada(
            "C",
            "Confrontacion numerica",
            "plantarse antes de que aparezca algo mas chico",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=0.9)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema C - Confrontacion numerica", ENUNCIADO)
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

    def reducir_a_dos_jugadas(self) -> None:
        """Por que alcanza con mirar una sola jugada de cada jugador.

        Cada jugada reemplaza el puntaje entero, asi que de las jugadas de un
        mismo jugador solo puede contar la ultima: las de antes no dejan
        ninguna huella y podia hacer esa ultima directamente.
        """
        arriba = subtitulo(
            "Cada jugada no suma nada: pisa el puntaje entero.", tam=26
        ).to_edge(UP, buff=0.65)
        self.play(Write(arriba), run_time=1.0)

        secuencia = SecuenciaJugadas(JUGADAS_EJEMPLO).move_to([0, 0.15, 0])
        secuencia.aparecer(self, tiempo=0.5)
        self.wait(0.3)

        abajo = subtitulo(
            "Una partida cualquiera, jugada por jugada.", tam=23
        ).move_to([0, -2.55, 0])
        self.play(FadeIn(abajo, shift=UP * 0.15), run_time=0.6)
        self.wait(0.9)

        secuencia.tachar(self, [0, 1], tiempo=0.8)
        secuencia.destacar(self, [2, 3], tiempo=0.5)
        nuevo_arriba = subtitulo(
            "De las jugadas de cada uno, la unica que puede contar es la ultima.", tam=26
        ).move_to(arriba)
        self.play(Transform(arriba, nuevo_arriba), run_time=0.8)
        self.wait(1.1)

        # El epigrafe primero y el arco despues: al revez, el arco pasaba mas
        # de un segundo en pantalla bajo la frase del paso anterior.
        nuevo_arriba = subtitulo(
            "La jugada de Agustin en 2 no dejo huella: podia ir derecho al 5.", tam=26
        ).move_to(arriba)
        nuevo_abajo = subtitulo(
            "Ya parado en 5, lo unico que importa es lo que viene despues del 5.", tam=23
        ).move_to(abajo)
        self.play(Transform(arriba, nuevo_arriba), Transform(abajo, nuevo_abajo), run_time=0.9)
        arco_a = secuencia.flecha_directa(self, 0, 2, ACENTO, tiempo=0.9)
        self.wait(1.4)

        nuevo_arriba = subtitulo(
            "Lo mismo para Brian: su jugada en 3 la pisa la de Agustin en 5.", tam=26
        ).move_to(arriba)
        nuevo_abajo = subtitulo(
            "La que le cuenta es la ultima, y esa la hace despues de la de Agustin.", tam=23
        ).move_to(abajo)
        self.play(Transform(arriba, nuevo_arriba), Transform(abajo, nuevo_abajo), run_time=0.9)
        arco_b = secuencia.flecha_directa(self, 1, 3, ACENTO_2, abajo=True, tiempo=0.9)
        self.wait(1.5)

        sobran = VGroup(secuencia.cartas[0], secuencia.cartas[1], secuencia.flechas)
        self.play(
            FadeOut(sobran),
            FadeOut(secuencia.cruces),
            FadeOut(arco_a),
            FadeOut(arco_b),
            run_time=0.6,
        )
        pareja = VGroup(secuencia.cartas[2], secuencia.cartas[3])
        nuevo_arriba = subtitulo(
            "Alcanza entonces con suponer una sola jugada de cada uno:", tam=26
        ).move_to(arriba)
        nuevo_abajo = subtitulo(
            "Agustin se planta en un i (o nunca juega, i=0) y Brian pisa con un y > i.",
            tam=23,
        ).move_to(abajo)
        self.play(
            pareja.animate.arrange(RIGHT, buff=1.1).move_to([0, 0.15, 0]),
            Transform(arriba, nuevo_arriba),
            Transform(abajo, nuevo_abajo),
            run_time=0.9,
        )
        flecha = Arrow(
            start=pareja[0].get_right(),
            end=pareja[1].get_left(),
            buff=0.06,
            stroke_width=3,
            color=TENUE,
            max_tip_length_to_length_ratio=0.4,
        )
        rotulo_flecha = Text(
            "y > i", font=FUENTE_MONO, color=TENUE, font_size=16
        ).next_to(flecha, UP, buff=0.1)
        self.play(FadeIn(flecha), FadeIn(rotulo_flecha), run_time=0.4)
        self.wait(1.6)

        self.play(
            FadeOut(pareja),
            FadeOut(flecha),
            FadeOut(rotulo_flecha),
            FadeOut(arriba),
            FadeOut(abajo),
            run_time=0.6,
        )

    def explicar_idea(self) -> None:
        self.reducir_a_dos_jugadas()

        pregunta = subtitulo(
            "Si Agustin se planta en la posicion i, ¿que puede hacer Brian despues?",
            tam=26,
        ).to_edge(UP, buff=0.7)
        self.play(FadeIn(pregunta, shift=UP * 0.2), run_time=0.8)
        self.wait(0.4)

        a_ej, b_ej = [3, 8, 2], [6, 1, 9]
        tablero = Confrontacion(a_ej, b_ej, ancho=7.0).move_to(ORIGIN + DOWN * 0.15)
        tablero.aparecer(self, tiempo=1.0)
        self.wait(0.5)

        self.play(FadeOut(pregunta), run_time=0.5)

        clave = subtitulo(
            "Brian se guarda el B mas chico que le queda, y lo usa si hace falta.",
            tam=24,
        ).to_edge(UP, buff=0.8)
        self.play(Write(clave), run_time=1.2)

        tablero.armar_techo(self, tiempo=0.6)
        self.wait(0.4)

        conclusion = subtitulo(
            "El resultado de plantarse en i es min(A en i, el techo de Brian).",
            tam=24,
        ).move_to(clave)
        self.play(Transform(clave, conclusion), run_time=0.9)
        self.wait(0.4)

        mejor = -INFINITO
        for i in range(len(a_ej) + 1):
            efectivo = tablero.evaluar(self, i, tiempo=0.8)
            nuevo_mejor = efectivo > mejor
            if nuevo_mejor:
                mejor = efectivo
            tablero.marcar_candidato(self, i, nuevo_mejor, tiempo=0.4)

        self.play(FadeOut(clave), run_time=0.3)
        tablero.marcar_ganador(self)
        moraleja = subtitulo(
            "Agustin elige donde plantarse: el mayor de esos minimos posibles.",
            tam=24,
        ).next_to(tablero, DOWN, buff=1.0)
        self.play(FadeIn(moraleja, shift=UP * 0.2), run_time=0.8)
        self.wait(1.3)

        desvanecer_todo(self)

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.3, tam_fuente=16)
        self.panel.to_edge(LEFT, buff=0.4)
        self.panel.shift(UP * 0.1)
        self.panel.aparecer(self)

        self.vars = PanelVariables(["n", "i", "techo[i]", "valor[i]", "mejor"], tam=18)
        self.vars.move_to([3.9, -1.1, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.7)

        self.terminal = Terminal(ancho=5.8, alto=1.7)
        self.terminal.move_to([3.9, -3.0, 0])
        self.terminal.mostrar_marco(self)
        self.wait(0.2)

    # ------------------------------------------------------------------ #

    def correr_caso(self, archivo: str, a: list[int], b: list[int], esperado: int) -> None:
        n = len(a)
        rotulo = subtitulo(f"caso {archivo}", tam=24).move_to([3.9, 3.6, 0])
        self.play(FadeIn(rotulo, shift=DOWN * 0.15), run_time=0.5)

        self.terminal.limpiar(self)
        entrada_txt = f"{n}\n{' '.join(map(str, a))}\n{' '.join(map(str, b))}"
        self.terminal.escribir_entrada(self, entrada_txt)

        self.panel.ir_a(self, L_LEER_N)
        self.vars.asignar(self, "n", n, color=ACENTO, tiempo=0.3)

        tablero = Confrontacion(a, b).move_to([3.6, 1.45, 0])
        self.panel.ir_a(self, L_LEER_A, tiempo=0.3)
        tablero.mostrar_fila_a(self, tiempo=0.6)
        self.panel.ir_a(self, L_LEER_B, tiempo=0.3)
        tablero.mostrar_fila_b(self, tiempo=0.6)

        self.panel.ir_a(self, L_TECHO_BUCLE)
        self.panel.ir_a(self, L_TECHO_ASIGNA, tiempo=0.3)
        tablero.armar_techo(self, tiempo=0.45 if n > 1 else 0.7)

        self.panel.ir_a(self, L_MEJOR_INIT)
        self.vars.asignar(self, "mejor", "-inf", color=TENUE, tiempo=0.3)
        self.panel.ir_a(self, L_BUCLE_MEJOR)
        self.panel.ir_a(self, L_MEJOR_ASIGNA, tiempo=0.3)

        mejor = -INFINITO
        for i in range(n + 1):
            self.vars.asignar(self, "i", i, color=ACENTO, tiempo=0.25)
            techo_i = tablero.techo[i]
            valor_i = tablero.valor_en[i]
            self.vars.asignar(
                self,
                "techo[i]",
                "inf" if techo_i >= INFINITO else techo_i,
                color=ACENTO_2,
                tiempo=0.25,
            )
            self.vars.asignar(self, "valor[i]", valor_i, color=ACENTO, tiempo=0.25)
            efectivo = tablero.evaluar(self, i, tiempo=0.55)
            nuevo_mejor = efectivo > mejor
            if nuevo_mejor:
                mejor = efectivo
            self.vars.asignar(
                self, "mejor", mejor, color=DESTACADO if nuevo_mejor else TENUE, tiempo=0.3
            )
            tablero.marcar_candidato(self, i, nuevo_mejor, tiempo=0.35)

        self.panel.ir_a(self, L_RETURN)
        self.panel.ir_a(self, L_IMPRIMIR, tiempo=0.3)

        assert mejor == esperado, f"{archivo}: se esperaba {esperado}, salio {mejor}"
        self.terminal.escribir_salida(self, str(mejor), color=POSITIVO)
        tablero.marcar_ganador(self)

        tilde = tilde_ok()
        tilde.next_to(self.terminal.texto_out, RIGHT, buff=0.6)
        self.play(FadeIn(tilde, scale=1.5), Flash(tilde, color=POSITIVO), run_time=0.7)
        self.wait(0.9)

        self.play(FadeOut(rotulo), FadeOut(tilde), FadeOut(tablero), run_time=0.5)

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("Confrontacion numerica", tam=36),
            subtitulo("El resultado es el mayor min(A en i, el techo de B despues de i).", tam=24),
            subtitulo("2 casos de ejemplo, 2 aciertos.", tam=24),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.2)
        self.play(FadeIn(cierre[2]), run_time=0.6)
        self.wait(1.6)
        self.play(FadeOut(cierre), run_time=0.8)
