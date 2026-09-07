"""Problema K - "Kilogramos excedidos" (TAP 2026).

Traduccion a Python de `K/K.cpp`.

El candado del abuelo Laino tiene N rueditas, cada una con los digitos del 0
al 8 (nueve posiciones, no diez): girar a la derecha suma 1 modulo 9, girar a
la izquierda resta 1 modulo 9.

La clave original de una ruedita era el digito d. Para volver a dejar el
candado en la combinacion "todo ceros", Laino tenia que girar esa ruedita d
veces a la izquierda: eso la lleva de d a d - d = 0 (siempre da cero, por
definicion). Pero como confunde izquierda con derecha, giro d veces a la
derecha, y la ruedita quedo mostrando:

    R = (d + d) mod 9 = 2*d mod 9

Nos dan R (lo que se ve hoy) y hay que recuperar d (la clave original). Como
9 es impar, 2 es invertible modulo 9: 2*5 = 10 = 1 (mod 9), asi que el
inverso de 2 es 5. Multiplicando ambos lados por 5:

    d = 5*R mod 9

y esa formula, aplicada digito a digito, es toda la solucion.
"""

from __future__ import annotations

import sys


def resolver(digitos: list[int]) -> list[int]:
    return [(5 * r) % 9 for r in digitos]


def main() -> None:
    datos = sys.stdin.read().split()
    n = int(datos[0])
    digitos = [int(x) for x in datos[1 : 1 + n]]
    print(" ".join(str(d) for d in resolver(digitos)))


if __name__ == "__main__":
    main()
