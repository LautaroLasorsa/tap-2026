"""Problema F - "Flujo de mensajes" (TAP 2026).

Traduccion a Python de `F/F.cpp`.

Hay una red de N estaciones y M enlaces bidireccionales. Las demoras de los
enlaces todavia no estan decididas: solo se sabe que son enteras y no
decrecientes, 1 <= w1 <= w2 <= ... <= wM. Para cada k entre 1 y M hay que dar
el infimo de

    f(w1, ..., wM) / (w1 + w2 + ... + wk)

donde f es el camino minimo de la estacion 1 a la N con esas demoras.

Idea. Toda sucesion no decreciente y positiva se rebana en "capas":

    w = c1 * (1,1,...,1) + c2 * (0,1,...,1) + ... + cM * (0,...,0,1)

con todos los ci >= 0. La capa i es el vector indicador del sufijo que arranca
en la posicion i. Para esa capa sola:

* el numerador vale la cantidad minima de enlaces con indice >= i que usa un
  camino de 1 a N (los enlaces de indice < i son gratis): eso es costos[i], y
  se calcula con una BFS 0-1;
* el denominador vale max(0, k - i + 1), las posiciones del sufijo que caen
  dentro de los primeros k.

f es un minimo de funciones lineales, o sea concava: f(sum ci * capa_i) >=
sum ci * f(capa_i). Como el denominador si es lineal, el cociente de una mezcla
nunca baja del mejor de los cocientes de las capas puras, y por lo tanto

    infimo(k) = min sobre i <= k de costos[i] / (k - i + 1)

Es un infimo y no un minimo porque la capa pura i > 1 tiene w1 = 0, que no esta
permitido; se la aproxima con (1, ..., 1, T, ..., T) y T -> infinito.

Complejidad: M BFS de 0-1 sobre el grafo, mas el barrido final, o sea
O(M * (N + M)), igual que el C++ original.
"""

from __future__ import annotations

import sys
from collections import deque

Grafo = list[list[tuple[int, int]]]


def _minimo_de_enlaces_caros(g: Grafo, n: int, nivel: int) -> int:
    """BFS 0-1: enlaces con indice >= `nivel` cuestan 1, los demas son gratis.

    Devuelve el costo minimo de llegar del nodo 0 al nodo n-1.
    """
    d = [-1] * n
    d[0] = 0
    cola = deque([0])
    while cola:
        u = cola.popleft()
        for v, indice in g[u]:
            caro = indice >= nivel
            candidato = d[u] + caro
            if d[v] != -1 and d[v] <= candidato:
                continue
            d[v] = candidato
            if caro:
                cola.append(v)
            else:
                cola.appendleft(v)
    return d[n - 1]


def resolver(n: int, aristas: list[tuple[int, int]]) -> list[float]:
    """Devuelve los M infimos, uno por cada k entre 1 y M."""
    m = len(aristas)
    g: Grafo = [[] for _ in range(n)]
    for indice, (a, b) in enumerate(aristas):
        g[a - 1].append((b - 1, indice))
        g[b - 1].append((a - 1, indice))

    costos = [_minimo_de_enlaces_caros(g, n, nivel) for nivel in range(m)]
    return [min(costos[i] / (k - i) for i in range(k)) for k in range(1, m + 1)]


def main() -> None:
    datos = iter(sys.stdin.buffer.read().split())
    n = int(next(datos))
    m = int(next(datos))
    aristas = [(int(next(datos)), int(next(datos))) for _ in range(m)]
    salida = "".join(f"{valor:.20f}\n" for valor in resolver(n, aristas))
    sys.stdout.write(salida)


if __name__ == "__main__":
    main()
