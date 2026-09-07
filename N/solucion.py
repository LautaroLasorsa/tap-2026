"""Problema N - "Numero de palabras" (TAP 2026).

Traduccion a Python de `N/N.cpp`.

Se pide contar las palabras de longitud N sobre un alfabeto de A letras que
tienen exactamente K subpalabras de longitud 3 que son palindromos (una
subpalabra es una ventana contigua: se obtiene sacando caracteres del
principio y del final, nunca del medio).

La idea clave: una ventana de 3 letras `s[i] s[i+1] s[i+2]` es palindromo si
y solo si `s[i] == s[i+2]` (la letra del medio no importa para nada). Eso
significa que la condicion solo vincula posiciones que estan a distancia 2,
es decir, posiciones de la misma paridad. Si separamos la palabra en su
"cadena par" (s[0], s[2], s[4], ...) y su "cadena impar" (s[1], s[3], ...),
cada ventana de longitud 3 se convierte en un paso *adyacente* dentro de una
de esas dos cadenas, y las dos cadenas son totalmente independientes entre
si.

Construyendo cada cadena letra por letra, cada paso o bien repite la letra
anterior (1 forma, cuenta como "palindromo") o cambia a otra letra distinta
(A - 1 formas). En total hay (N - 2) pasos entre las dos cadenas juntas (los
mismos N - 2 posiciones i = 0 .. N-3 del enunciado), y no importa en cual de
las dos cadenas cae cada paso "igual": lo unico que importa es cuantos de
los N - 2 pasos son "igual" en total. Entonces:

* elegir cuales K de los (N - 2) pasos son "igual": C(N-2, K) formas,
* los (N - 2 - K) pasos restantes son "distinto": (A - 1) formas cada uno,
* las dos cadenas empiezan cada una con una letra libre: A * A formas.

Multiplicando: A^2 * (A-1)^(N-2-K) * C(N-2, K), todo modulo 998244353. Si
N < 3 no hay ninguna ventana de longitud 3, asi que todas las A^N palabras
cumplen si K == 0, y ninguna si K > 0.
"""

from __future__ import annotations

import sys

MOD = 998244353


def _factoriales(maxn: int) -> tuple[list[int], list[int]]:
    """Factoriales y sus inversos modulares 0..maxn (mod MOD)."""
    fact = [1] * (maxn + 1)
    for i in range(1, maxn + 1):
        fact[i] = fact[i - 1] * i % MOD
    inv_fact = [1] * (maxn + 1)
    inv_fact[maxn] = pow(fact[maxn], MOD - 2, MOD)
    for i in range(maxn, 0, -1):
        inv_fact[i - 1] = inv_fact[i] * i % MOD
    return fact, inv_fact


def resolver(n: int, k: int, a: int) -> int:
    if n <= 2:
        # Sin ventanas de longitud 3: todas las palabras cumplen si K == 0.
        return pow(a, n, MOD) if k == 0 else 0

    pasos = n - 2  # cantidad total de ventanas (= pasos entre las 2 cadenas)
    if k > pasos:
        return 0

    fact, inv_fact = _factoriales(pasos)
    combinaciones = fact[pasos] * inv_fact[pasos - k] % MOD * inv_fact[k] % MOD
    return a * a % MOD * pow(a - 1, pasos - k, MOD) % MOD * combinaciones % MOD


def main() -> None:
    n, k, a = (int(x) for x in sys.stdin.read().split())
    print(resolver(n, k, a))


if __name__ == "__main__":
    main()
