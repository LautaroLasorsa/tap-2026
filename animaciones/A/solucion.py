"""Problema A - "A la mitad" (TAP 2026).

Traduccion a Python de `A/A.cpp`.

La competencia dura 5 horas. Dado el tiempo transcurrido en horas, minutos y
segundos, hay que decidir si estamos antes ('-'), justo en ('=') o despues
('+') de la mitad de la prueba.

La solucion es la de siempre para problemas de tiempo: llevar todo a una sola
unidad (segundos) y comparar dos numeros.
"""

from __future__ import annotations

import sys

DURACION = 5 * 3600  # 5 horas en segundos = 18000
MITAD = DURACION // 2  # 2 h 30 min       =  9000


def resolver(h: int, m: int, s: int) -> str:
    transcurrido = h * 3600 + m * 60 + s
    if transcurrido < MITAD:
        return "-"
    if transcurrido == MITAD:
        return "="
    return "+"


def main() -> None:
    h, m, s = (int(x) for x in sys.stdin.read().split())
    print(resolver(h, m, s))


if __name__ == "__main__":
    main()
