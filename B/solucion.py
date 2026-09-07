"""Problema B - "Bitacora rosarina" (TAP 2026).

Traduccion a Python de `B/B.cpp`.

Los rosarinos toman una palabra, duplican una de sus vocales y agregan la
palabra GAS entre ambas copias. Por ejemplo: ROSARINO -> ROSARIINO ->
ROSARIGASINO. Dada la palabra ya codificada, hay que deshacer la transformacion.

La idea es una ventana deslizante de 5 caracteres: si en la posicion i se ve
el patron "vocal, G, A, S, la misma vocal", ese tramo pudo haber sido
generado asi, y la palabra original es todo lo que queda sacando el "GAS" y
una de las dos copias de la vocal. Puede haber mas de una ventana que
encaje (a veces en la misma palabra decodificada, a veces en dos distintas),
por eso se junta todo en un `set`: si termina vacio no hay decodificacion
posible, si tiene una sola palabra esa es la respuesta, y si tiene mas de una
la traduccion es ambigua.
"""

from __future__ import annotations

import sys

VOCALES = set("AEIOU")


def resolver(s: str) -> str:
    candidatos = {
        s[: i + 1] + s[i + 5 :]
        for i in range(len(s) - 4)
        if s[i] == s[i + 4] and s[i] in VOCALES and s[i + 1 : i + 4] == "GAS"
    }
    if not candidatos:
        return "-"
    if len(candidatos) > 1:
        return "+"
    return next(iter(candidatos))


def main() -> None:
    s = sys.stdin.read().split()[0]
    print(resolver(s))


if __name__ == "__main__":
    main()
