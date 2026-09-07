"""Problema L - "Llenando el album" (TAP 2026).

Traduccion a Python de `L/L.cpp`.

El album tiene M huecos en hilera; sobre el hueco i solo entra la figurita i, y
solo se puede pegar si queda mas a la derecha que todas las ya pegadas. Cada
pack trae siempre las mismas N figuritas A_1..A_N en el mismo orden, y se puede
mirar de izquierda a derecha o dado vuelta.

Primera respuesta: la maxima cantidad de figuritas pegadas es la cantidad de
valores *distintos* del pack. Un valor repetido no aporta un hueco nuevo, y
cada valor distinto se puede conseguir gastando un pack dedicado.

Segunda respuesta: los huecos a llenar son justamente esos valores distintos,
en orden creciente, y un pack solo puede cubrir un tramo *consecutivo* de esa
lista (pegar en orden creciente de hueco exige posiciones crecientes en el
orden de lectura). Entonces alcanza ser golosos: con el pack actual llegar lo
mas lejos posible, y para eso probar las dos orientaciones y quedarse con la
mejor.

`alcance(x, adelante)` devuelve el primer hueco que el pack NO logra llenar
arrancando en `x`: recorre los huecos en orden y para cada uno busca, con
busqueda binaria sobre las posiciones de esa figurita dentro del pack, la
primera ocurrencia todavia utilizable. Cada pack avanza `x` al menos un hueco y
el recorrido de `x` es monotono, asi que el total es O((N + M) log N).
"""

from __future__ import annotations

import sys
from bisect import bisect_left, bisect_right


def _elegir(posiciones: list[int], i: int, adelante: bool) -> int | None:
    """Primera posicion usable de esta figurita, o None si no queda ninguna.

    Leyendo el pack hacia adelante hace falta una posicion >= i; leyendo el
    pack dado vuelta, una posicion <= i.
    """
    if adelante:
        j = bisect_left(posiciones, i)
        return posiciones[j] if j < len(posiciones) else None
    j = bisect_right(posiciones, i) - 1
    return posiciones[j] if j >= 0 else None


def resolver(n: int, m: int, a: list[int]) -> tuple[int, int]:
    """Devuelve (figuritas pegadas, packs comprados)."""
    huecos = m + 1  # los valores van de 1 a m; el hueco 0 no existe
    en: list[list[int]] = [[] for _ in range(huecos)]
    for posicion, valor in enumerate(a):
        en[valor].append(posicion)
    distintos = sum(1 for posiciones in en if posiciones)

    def alcance(x: int, adelante: bool) -> int:
        i = 0 if adelante else n - 1
        while x < huecos and 0 <= i < n:
            if not en[x]:
                x += 1
                continue
            j = _elegir(en[x], i, adelante)
            if j is None:
                return x
            i = j + 1 if adelante else j - 1
            x += 1
        return x

    packs = 0
    x = 0
    while x < huecos:
        while x < huecos and not en[x]:
            x += 1
        if x == huecos:
            break
        packs += 1
        x = max(alcance(x, True), alcance(x, False))
    return distintos, packs


def main() -> None:
    datos = sys.stdin.read().split()
    n, m = int(datos[0]), int(datos[1])
    a = [int(t) for t in datos[2 : 2 + n]]
    distintos, packs = resolver(n, m, a)
    print(distintos, packs)


if __name__ == "__main__":
    main()
