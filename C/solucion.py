"""Problema C - "Confrontacion numerica" (TAP 2026).

Traduccion a Python de `C/C.cpp`.

Agustin y Brian se turnan (empieza Agustin). En su turno, cada uno puede
pasar, o "avanzar" a un indice y mas adelante del actual: al hacerlo el
puntaje se pisa por completo con Ay (si es turno de Agustin) o By (si es
turno de Brian). El juego termina cuando los dos pasan seguido. Agustin
quiere el puntaje final mas alto posible, Brian lo quiere lo mas bajo posible.

La idea: en vez de pensar en la secuencia de turnos, pensar en donde se
"plantaria" Agustin al final. Si la ultima jugada de Agustin fuera en el
indice i (o directamente nunca jugar, i = 0, con puntaje 0), lo unico que le
puede pasar despues es que Brian pise ese valor con algun By, con y > i.
Brian, jugando optimo, siempre se puede guardar el B mas chico de todo lo que
queda despues de i (nunca conviene gastarlo antes de tiempo), asi que el
"techo" que Agustin enfrenta al plantarse en i es el minimo de B en el
sufijo (i, N]. El resultado de plantarse en i es entonces min(A_i, techo_i),
y Agustin elige el i que maximiza eso.

Ese minimo de B por sufijo se calcula barriendo el arreglo de derecha a
izquierda (la misma idea que un "maximo por sufijo", pero con minimo).
"""

from __future__ import annotations

import sys

INFINITO = 2_000_000_000


def resolver(a: list[int], b: list[int]) -> int:
    n = len(a)
    techo = [INFINITO] * (n + 1)  # techo[i] = min(B[i+1..N]), techo[N] = +inf
    for i in range(n - 1, -1, -1):
        techo[i] = min(techo[i + 1], b[i])

    valor = [0] + a  # valor[i] = puntaje si Agustin se planta en i (0 = nunca jugo)
    mejor = -INFINITO
    for i in range(n + 1):
        mejor = max(mejor, min(valor[i], techo[i]))
    return mejor


def main() -> None:
    datos = sys.stdin.read().split()
    it = iter(datos)
    n = int(next(it))
    a = [int(next(it)) for _ in range(n)]
    b = [int(next(it)) for _ in range(n)]
    print(resolver(a, b))


if __name__ == "__main__":
    main()
