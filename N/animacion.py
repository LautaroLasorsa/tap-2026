"""Animacion del Problema N - "Numero de palabras" (TAP 2026).

Render:
    uv run manim render -qh N/animacion.py ProblemaN
"""

from __future__ import annotations

import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from manim import (  # noqa: E402
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Arrow,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    Flash,
    Line,
    Scene,
    Square,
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
    POSITIVO,
    TENUE,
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
from N.solucion import resolver as resolver_referencia  # noqa: E402

configurar()

MOD = 998244353

CODIGO = """from math import comb

MOD = 998244353

def resolver(n, k, a):
    if n <= 2:
        return pow(a, n, MOD) if k == 0 else 0
    pasos = n - 2
    if k > pasos:
        return 0
    c = comb(pasos, k) % MOD
    distinto = pow(a - 1, pasos - k, MOD)
    return a * a % MOD * distinto % MOD * c % MOD

n, k, a = map(int, input().split())
print(resolver(n, k, a))"""

# Indices (0-based) de las lineas del panel de codigo.
L_IF_PEQUENO = 5
L_RET_PEQUENO = 6
L_PASOS = 7
L_IF_KMAYOR = 8
L_RET_CERO = 9
L_COMB = 10
L_DISTINTO = 11
L_RETORNO = 12
L_LEER = 14
L_IMPRIMIR = 15

# (archivo, (n, k, a), esperado). Los tres primeros son los ejemplos del
# enunciado; N4 es un caso extra del repo que no esta en el cuaderno, pensado
# para cubrir el caso borde N = 1.
CASOS = [
    ("N1.in", (3, 1, 2), 4),
    ("N2.in", (5, 2, 3), 54),
    ("N3.in", (2, 1, 26), 0),
    ("N4.in", (1, 0, 26), 26),
]

ENUNCIADO = [
    (
        None,
        "Se te dan tres enteros N, K y A. Tu tarea es calcular el numero de "
        "palabras de longitud N que contienen exactamente K subpalabras de "
        "longitud 3 que sean palindromos, usando solo las primeras A letras "
        "del alfabeto.",
    ),
    (
        None,
        "Una subpalabra es una palabra que se obtiene de la original sacando "
        "algunos caracteres (posiblemente cero) del principio y algunos del "
        "final: siempre queda un pedazo contiguo, nunca se sacan letras del "
        "medio.",
    ),
    (
        None,
        "Un palindromo es una palabra que se lee igual de izquierda a derecha "
        "que de derecha a izquierda, como SOMOS o NEUQUEN.",
    ),
]

ENTRADA_SALIDA = [
    (
        "Entrada",
        "Una linea con tres enteros N, K y A (1 <= N <= 10^6, 0 <= K <= 10^6, "
        "2 <= A <= 26).",
    ),
    (
        "Salida",
        "Un unico entero: la cantidad de palabras que cumplen las condiciones, "
        "modulo 998244353.",
    ),
]

EJEMPLOS_ENUNCIADO = [("3 1 2", "4"), ("5 2 3", "54"), ("2 1 26", "0")]


def tilde_ok() -> VGroup:
    """Un tilde dibujado a mano (no dependemos de que la fuente tenga el glifo)."""
    trazo_corto = Line([-0.18, 0.02, 0], [-0.05, -0.15, 0])
    trazo_largo = Line([-0.05, -0.15, 0], [0.22, 0.22, 0])
    return VGroup(trazo_corto, trazo_largo).set_stroke(POSITIVO, width=6)


class BarraDePasos(VGroup):
    """Metafora del problema.

    Una ventana de 3 letras es palindromo si y solo si su primera y su
    tercera letra son iguales: la del medio no importa. Eso vincula solo
    posiciones separadas por 2, o sea de la misma paridad. Separando la
    palabra en su cadena de posiciones pares y su cadena de posiciones
    impares, cada ventana pasa a ser un paso *adyacente* dentro de una de
    esas dos cadenas independientes.

    Las dos "semillas" son las primeras letras de cada cadena (libres: A
    formas cada una). Cada celda es uno de los `pasos` = N - 2 pasos entre
    letras consecutivas: "igual" (repite, 1 forma) o "distinto" (cambia,
    A - 1 formas). No importa a que cadena pertenece cada paso, solo cuantos
    son "igual" en total.
    """

    def __init__(self, ancho_celda: float = 0.46):
        super().__init__()
        self.ancho_celda = ancho_celda
        self.semillas = VGroup(self._semilla(ACENTO), self._semilla(ACENTO_2))
        self.semillas.arrange(RIGHT, buff=0.22)
        self.celdas = VGroup()
        self.rotulo = Text(" ", font=FUENTE_MONO, color=TENUE, font_size=18)
        self.rotulo.next_to(self.semillas, DOWN, buff=0.25)
        self.add(self.semillas, self.celdas, self.rotulo)
        self._armada = False

    def _semilla(self, color) -> VGroup:
        circulo = Circle(
            radius=0.17, color=color, fill_color=color, fill_opacity=0.85, stroke_width=0
        )
        letra = Text("A", font=FUENTE_MONO, color=DESTACADO, font_size=16, weight="BOLD")
        letra.move_to(circulo).set_color("#0E1116")
        return VGroup(circulo, letra)

    def armar(self, escena: Scene, pasos: int, tiempo: float = 0.5) -> None:
        """(Re)arma la fila de celdas para un `pasos` = N - 2 dado."""
        nuevas = VGroup()
        for _ in range(max(pasos, 0)):
            nuevas.add(
                Square(side_length=self.ancho_celda, stroke_color=TENUE, stroke_width=2)
            )
        if len(nuevas) > 0:
            nuevas.arrange(RIGHT, buff=0.1)
        nuevas.next_to(self.semillas, RIGHT, buff=0.4)
        if pasos == 1:
            texto = "1 paso"
        elif pasos > 1:
            texto = f"{pasos} pasos"
        else:
            texto = "sin pasos (N <= 2)"
        nuevo_rotulo = Text(texto, font=FUENTE_MONO, color=TENUE, font_size=18)
        nuevo_rotulo.next_to(VGroup(self.semillas, nuevas), DOWN, buff=0.25)

        anims = [FadeIn(nuevas), FadeIn(nuevo_rotulo)]
        if self._armada:
            anims += [FadeOut(self.celdas), FadeOut(self.rotulo)]
        escena.play(*anims, run_time=tiempo)
        self.remove(self.celdas, self.rotulo)
        self.celdas, self.rotulo = nuevas, nuevo_rotulo
        self.add(self.celdas, self.rotulo)
        self._armada = True

    def marcar(self, escena: Scene, k: int, tiempo: float = 0.6) -> None:
        """Colorea las primeras k celdas como 'igual' y el resto 'distinto'."""
        anims = []
        for i, celda in enumerate(self.celdas):
            if i < k:
                anims.append(celda.animate.set_fill(POSITIVO, opacity=0.55))
            else:
                anims.append(celda.animate.set_fill(TENUE, opacity=0.22))
        if anims:
            escena.play(*anims, run_time=tiempo)

    def atenuar_semillas(self, escena: Scene) -> None:
        escena.play(self.semillas.animate.set_opacity(0.15), run_time=0.3)

    def restaurar_semillas(self, escena: Scene) -> None:
        escena.play(self.semillas.animate.set_opacity(1.0), run_time=0.3)


class ProblemaN(Scene):
    def construct(self) -> None:
        self.calculo: Text | None = None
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
            "N",
            "Numero de palabras",
            "solo importan las posiciones separadas de a 2",
        )
        self.play(FadeIn(placa[0], scale=0.7), run_time=0.9)
        self.play(Write(placa[1]), run_time=0.9)
        self.play(FadeIn(placa[2], shift=UP * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(placa), run_time=0.6)

    def mostrar_enunciado(self) -> None:
        """El enunciado completo, en dos paginas, antes de explicar nada."""
        relato = PaginaEnunciado("Problema N - Numero de palabras", ENUNCIADO)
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
            "Una ventana de 3 letras s[i] s[i+1] s[i+2] es palindromo si y "
            "solo si s[i] = s[i+2].",
            tam=27,
        ).to_edge(UP, buff=0.85)
        self.play(Write(enunciado), run_time=1.2)

        # La letra del medio nunca aparece en la condicion.
        caja = lambda t, c: VGroup(  # noqa: E731
            Square(side_length=0.75, color=c, stroke_width=2.5),
            Text(t, font=FUENTE_MONO, color=c, font_size=26),
        )
        s0 = caja("s[i]", ACENTO)
        s1 = caja("s[i+1]", TENUE)
        s2 = caja("s[i+2]", ACENTO)
        ventana = VGroup(s0, s1, s2).arrange(RIGHT, buff=0.35).move_to(UP * 1.1)
        for c in ventana:
            c[1].move_to(c[0])
        self.play(FadeIn(ventana, shift=UP * 0.2), run_time=0.9)

        arco = Arrow(
            s0.get_top(), s2.get_top(), path_arc=-2.2, color=POSITIVO,
            stroke_width=4, buff=0.15,
        )
        etiqueta_arco = Text(
            "tienen que ser iguales", font=FUENTE_MONO, color=POSITIVO, font_size=20
        ).next_to(arco, UP, buff=0.12)
        self.play(Create(arco), FadeIn(etiqueta_arco), run_time=0.9)
        self.play(s1.animate.set_opacity(0.25), run_time=0.6)
        no_importa = Text(
            "no importa", font=FUENTE_MONO, color=TENUE, font_size=18
        ).next_to(s1, DOWN, buff=0.15)
        self.play(FadeIn(no_importa), run_time=0.5)
        self.wait(0.8)
        self.play(
            FadeOut(VGroup(ventana, arco, etiqueta_arco, no_importa)), run_time=0.5
        )

        # Separar por paridad: dos cadenas independientes.
        explicacion = subtitulo(
            "Eso solo vincula posiciones de la misma paridad: separemos la "
            "palabra en dos cadenas.",
            tam=26,
        ).next_to(enunciado, DOWN, buff=0.35)
        self.play(FadeIn(explicacion, shift=UP * 0.2), run_time=0.8)

        def fila(cant: int, color) -> VGroup:
            puntos = VGroup(*[Circle(radius=0.14, color=color, fill_color=color,
                                      fill_opacity=0.85, stroke_width=0)
                               for _ in range(cant)])
            puntos.arrange(RIGHT, buff=0.55)
            flechas = VGroup(*[
                Arrow(puntos[i].get_right(), puntos[i + 1].get_left(),
                      buff=0.03, stroke_width=3, color=color,
                      max_tip_length_to_length_ratio=0.35)
                for i in range(cant - 1)
            ])
            return VGroup(puntos, flechas)

        pares = fila(4, ACENTO)
        impares = fila(3, ACENTO_2)
        rotulo_pares = Text(
            "posiciones pares", font=FUENTE_MONO, color=ACENTO, font_size=18
        )
        rotulo_impares = Text(
            "posiciones impares", font=FUENTE_MONO, color=ACENTO_2, font_size=18
        )
        filas = VGroup(
            VGroup(pares, rotulo_pares).arrange(DOWN, buff=0.15),
            VGroup(impares, rotulo_impares).arrange(DOWN, buff=0.15),
        ).arrange(DOWN, buff=0.55).move_to(DOWN * 0.55)
        self.play(FadeIn(filas[0], shift=UP * 0.15), run_time=0.7)
        self.play(FadeIn(filas[1], shift=UP * 0.15), run_time=0.7)
        self.wait(0.4)

        pasos_texto = subtitulo(
            "cada paso: repite la letra (1 forma) o cambia (A-1 formas)",
            tam=22,
        ).next_to(filas, DOWN, buff=0.4)
        self.play(FadeIn(pasos_texto, shift=UP * 0.15), run_time=0.7)
        self.wait(0.6)
        self.play(FadeOut(filas), FadeOut(pasos_texto), run_time=0.5)

        # No importa a que cadena pertenece cada paso: solo cuantos son
        # "igual" en total, entre los N - 2 pasos combinados.
        idea_clave = subtitulo(
            "No importa de que cadena es cada paso: solo cuantos son "
            "'igual' entre los N-2 en total.",
            tam=24,
        ).move_to(DOWN * 0.2)
        self.play(Write(idea_clave), run_time=1.1)

        barra_demo = BarraDePasos()
        barra_demo.move_to(DOWN * 1.4)
        barra_demo.armar(self, 5, tiempo=0.01)
        self.add(barra_demo)
        barra_demo.marcar(self, 2)
        self.wait(0.5)

        formula = Text(
            "A^2 · (A-1)^(pasos-K) · C(pasos, K)",
            font=FUENTE_MONO,
            color=DESTACADO,
            font_size=28,
        ).next_to(barra_demo, DOWN, buff=0.45)
        self.play(Write(formula), run_time=1.1)
        self.wait(1.4)

        desvanecer_todo(self)

    def armar_tablero(self) -> None:
        self.panel = PanelCodigo(CODIGO, ancho=6.3, tam_fuente=17)
        self.panel.to_edge(LEFT, buff=0.5)
        self.panel.shift(UP * 0.15)
        self.panel.aparecer(self)

        self.barra = BarraDePasos()
        self.barra.move_to([3.6, 1.9, 0])
        self.play(FadeIn(self.barra, shift=UP * 0.2), run_time=0.8)

        self.vars = PanelVariables(["n", "k", "a", "ans"], tam=26)
        self.vars.move_to([2.3, -0.8, 0])
        self.play(FadeIn(self.vars, shift=UP * 0.2), run_time=0.7)

        self.terminal = Terminal(ancho=5.6, alto=1.8)
        self.terminal.move_to([3.6, -2.7, 0])
        self.terminal.mostrar_marco(self)
        self.wait(0.3)

    # ------------------------------------------------------------------ #

    def mostrar_calculo(self, texto: str, color=DESTACADO, tiempo: float = 0.6) -> None:
        nuevo = Text(texto, font=FUENTE_MONO, color=color, font_size=22)
        nuevo.move_to([3.6, 0.75, 0])
        anims = [FadeIn(nuevo, shift=UP * 0.12)]
        if self.calculo is not None:
            anims.append(FadeOut(self.calculo, shift=UP * 0.12))
        self.play(*anims, run_time=tiempo)
        if self.calculo is not None:
            self.remove(self.calculo)
        self.calculo = nuevo
        self.add(nuevo)

    def correr_caso(
        self, archivo: str, entrada: tuple[int, int, int], esperado: int
    ) -> None:
        n, k, a = entrada
        rotulo = subtitulo(f"caso {archivo}", tam=24).move_to([2.0, 3.35, 0])
        self.play(FadeIn(rotulo, shift=DOWN * 0.15), run_time=0.5)

        self.terminal.limpiar(self)
        self.terminal.escribir_entrada(self, f"{n} {k} {a}")
        self.panel.ir_a(self, L_LEER)
        for nombre, valor in zip("nka", entrada):
            self.vars.asignar(self, nombre, valor, color=ACENTO, tiempo=0.35)

        self.panel.ir_a(self, L_IF_PEQUENO, tiempo=0.4)
        if n <= 2:
            self.barra.atenuar_semillas(self)
            self.barra.armar(self, 0)
            self.panel.ir_a(self, L_RET_PEQUENO)
            if k == 0:
                resultado = pow(a, n, MOD)
                self.mostrar_calculo(f"{a}^{n} = {resultado}", color=POSITIVO)
            else:
                resultado = 0
                self.mostrar_calculo(f"K={k} != 0  ->  0", color=TENUE)
        else:
            self.barra.restaurar_semillas(self)
            pasos = n - 2
            self.panel.ir_a(self, L_PASOS, tiempo=0.4)
            self.barra.armar(self, pasos)
            self.mostrar_calculo(f"pasos = {n} - 2 = {pasos}")
            self.panel.ir_a(self, L_IF_KMAYOR, tiempo=0.4)
            self.panel.ir_a(self, L_COMB, tiempo=0.4)
            c = comb(pasos, k) % MOD
            self.barra.marcar(self, k)
            self.mostrar_calculo(f"C({pasos},{k}) = {c}")
            self.panel.ir_a(self, L_DISTINTO, tiempo=0.4)
            distinto = pow(a - 1, pasos - k, MOD)
            self.mostrar_calculo(f"({a}-1)^{pasos - k} = {distinto}")
            self.panel.ir_a(self, L_RETORNO, tiempo=0.4)
            resultado = a * a % MOD * distinto % MOD * c % MOD
            self.mostrar_calculo(
                f"{a}^2 · {distinto} · {c} = {resultado}", color=POSITIVO
            )

        assert resultado == esperado, f"{archivo}: se esperaba {esperado}, salio {resultado}"
        assert resolver_referencia(n, k, a) == esperado, f"{archivo}: solucion.py no coincide"

        self.vars.asignar(self, "ans", resultado, color=DESTACADO)
        self.panel.ir_a(self, L_IMPRIMIR)
        self.terminal.escribir_salida(self, str(resultado), color=POSITIVO)

        tilde = tilde_ok()
        tilde.next_to(self.terminal.texto_out, RIGHT, buff=0.6)
        self.play(FadeIn(tilde, scale=1.5), Flash(tilde, color=POSITIVO), run_time=0.7)
        self.wait(0.9)

        self.play(FadeOut(rotulo), FadeOut(tilde), FadeOut(self.calculo), run_time=0.4)
        self.remove(self.calculo)
        self.calculo = None

    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        desvanecer_todo(self)
        cierre = VGroup(
            titulo("Numero de palabras", tam=36),
            subtitulo(
                "s[i] = s[i+2] separa la palabra en dos cadenas independientes.",
                tam=27,
            ),
            subtitulo(
                "Elegir cuales pasos son iguales: A^2 (A-1)^(pasos-K) C(pasos,K).",
                tam=25,
            ),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(cierre[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(cierre[1]), run_time=1.2)
        self.play(FadeIn(cierre[2]), run_time=0.6)
        self.wait(1.6)
        self.play(FadeOut(cierre), run_time=0.8)
