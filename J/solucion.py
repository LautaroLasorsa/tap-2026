"""Problema J - "Jugando TAPum" (TAP 2026).

Traduccion a Python de `J/J.cpp`.

Nos dan una cadena de N caracteres con la misma cantidad de 'T', 'A' y 'P'.
Una jugada elige tres caracteres *consecutivos* y distintos dos a dos y los
borra (los que quedan conservan su orden relativo). Hay que decidir si se
puede vaciar la cadena entera.

Idea. Pensemos en el primer caracter del rango que queremos vaciar. En algun
momento se va a ir en una jugada, junto con otros dos caracteres que en ese
instante estan pegados a el: dos posiciones i < j del rango. Para que los
tres queden consecutivos, todo lo que hay entre medio tiene que haberse
borrado antes, y por si solo. O sea que el rango [L, R) se puede vaciar si
existen L < i < j < R con s[L], s[i], s[j] distintos dos a dos y con los tres
huecos [L+1, i), [i+1, j), [j+1, R) vaciables cada uno por su cuenta.

Eso da un DP sobre intervalos, `dp[L][R]`, que solo tiene sentido cuando
R - L es multiplo de 3. La busqueda del par (i, j) se hace con mascaras de
bits: para un i fijo, los j candidatos son la interseccion de cuatro
conjuntos (los distintos de s[L], los distintos de s[i], los que cierran el
hueco [i+1, j) y los que cierran el hueco [j+1, R)). Con enteros de Python
como bitsets eso es una sola operacion, igual que el `bitset` del C++.

Costo: O(N^2) intervalos por O(N) candidatos i por O(N / 64) palabras da
O(N^4 / 64) en el peor caso. La cota se ve fea pero es muy floja: solo los
i congruentes con L+1 modulo 3 entran al lazo y el `break` corta en el primer
testigo, asi que en la practica el conteo de intersecciones queda cerca de
O(N^2) y el total, cerca de O(N^3 / 64).

Guardamos el DP dos veces: `dp[L]` es el conjunto de R validos para ese L
(la fila) y `dpT[R]` el conjunto de L-1 validos para ese R (la traspuesta),
porque las mascaras necesitan leerlo por fila y por columna.
"""

from __future__ import annotations

import sys


def distintos(s: str) -> list[int]:
    """`distintos(s)[i]` = mascara de las posiciones j con `s[j] != s[i]`."""
    todos = (1 << len(s)) - 1
    posiciones: dict[str, int] = {}
    for j, c in enumerate(s):
        posiciones[c] = posiciones.get(c, 0) | (1 << j)
    return [todos ^ posiciones[c] for c in s]


def resolver(s: str) -> str:
    n = len(s)
    if n % 3:
        return "N"

    dif = distintos(s)
    # dp[L]  : mascara de los R tales que [L, R) se puede vaciar.
    # dpT[R] : mascara de los L-1 tales que [L, R) se puede vaciar.
    # Los rangos vacios [i, i) arrancan en true; `(1 << i) >> 1` es 1 << (i-1)
    # y da 0 justo para i = 0, que es el caso sin L-1.
    dp = [1 << i for i in range(n + 1)]
    dpT = [(1 << i) >> 1 for i in range(n + 1)]

    for largo in range(3, n + 1, 3):
        for L in range(n - largo + 1):
            R = L + largo
            # Candidatos a i: cierran el hueco [L+1, i), difieren de s[L] y
            # caen dentro del rango.
            cand = dp[L + 1] & dif[L] & ((1 << R) - 1)
            while cand:
                bajo = cand & -cand
                i = bajo.bit_length() - 1
                cand ^= bajo
                js = dif[L] & dif[i] & dp[i + 1] & dpT[R]
                if js:
                    dp[L] |= 1 << R
                    dpT[R] |= (1 << L) >> 1
                    break

    return "S" if dp[0] >> n & 1 else "N"


def main() -> None:
    print(resolver(sys.stdin.read().split()[0]))


if __name__ == "__main__":
    main()
