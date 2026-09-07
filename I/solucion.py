"""Problema I - "Incertidumbre en el torneo" (TAP 2026).

Traduccion a Python de `I/I.cpp`.

N amigos juegan un torneo de K rondas independientes; en cada ronda gana
exactamente un jugador y suma un punto. Al final, si el puntaje maximo lo
alcanza un unico jugador hay campeon; si lo alcanzan dos o mas, es empate.

Como el resultado de cada ronda es libre (cualquiera puede ganar cualquier
ronda), la pregunta es existencial: dado N y K, hay que decidir si SIEMPRE
va a haber un unico campeon sin importar como caigan las rondas ('S'), o si
existe al menos un reparto de las K rondas entre los N jugadores que termine
en empate por el primer puesto ('N').

La idea (ver la animacion para el desarrollo con dibujos):

* Con K = 1 solo hay un punto para repartir: gana quien se lo lleve y nadie
  mas llega a esa marca. Unico campeon siempre. -> 'S'
* Con exactamente N = 2 jugadores, los K puntos se reparten entre dos
  columnas: para empatarlas hace falta partir K por la mitad, y eso solo es
  posible si K es par. Si K es impar, las dos columnas quedan separadas por
  al menos 1 punto: unico campeon siempre. -> 'S' si K es impar, 'N' si es
  par.
* Con N >= 3 jugadores y K >= 2, siempre se puede armar un empate: se reparte
  parejo entre dos jugadores y lo que sobra (a lo sumo 1, si K es impar) se
  le da a un tercero, que nunca llega a superarlos. -> 'N'

Complejidad O(1): solo hay que mirar la paridad de K y si N vale 2.
"""

from __future__ import annotations

import sys


def resolver(n: int, k: int) -> str:
    if k == 1:
        return "S"
    if n == 2:
        return "S" if k % 2 == 1 else "N"
    return "N"


def main() -> None:
    n, k = (int(x) for x in sys.stdin.read().split())
    print(resolver(n, k))


if __name__ == "__main__":
    main()
