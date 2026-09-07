"""Problema M - "Mendocinos maniobrando malbec" (TAP 2026).

Traduccion a Python de `M/M.cpp`.

Hay N barriles en hilera, numerados 1..N desde la base de la montania hasta la
cumbre, cada uno con una capacidad fija. Dos operaciones, M veces:

* `1 B V`: se echan V litros en el barril B. Lo que no entra rebalsa al barril
  B-1, y de ahi al B-2, y asi hasta el barril 1; lo que sobra cae al piso.
* `2 L R`: un enologo se lleva todo el malbec de los barriles L..R (que quedan
  vacios) y hay que decir cuantos litros se llevo.

Simular la cascada barril por barril es O(N) por deposito, o sea O(N*M) = 4e10
en el peor caso. La idea es un **segment tree con lazy** sobre las posiciones
0..lar-1, donde la posicion 0 es el piso (capacidad infinita) y la posicion i
es el barril i. Cada nodo guarda:

* `cap[i]`: la suma de capacidades de su subarbol (fija),
* `suma[i]`: cuanto malbec hay en su subarbol,
* un lazy `(borrar, llenar)`: "vaciate y despues absorbe `llenar` litros" o
  simplemente "absorbe `llenar` litros".

La clave es que "echar litros en el rango [0..B]" se resuelve bajando por el
arbol **primero por el hijo derecho** (el lado de la cumbre): el derecho
absorbe `min(resto, libre_derecho)` y el izquierdo se queda con el resto. En
cuanto un subarbol entra completo dentro del rango, la operacion se aplica como
lazy en O(1), sin importar cuantos barriles tenga adentro: el lazy sabe
repartirse sola cuando hay que bajarla (`_bajar`). Con eso cada deposito y cada
retiro son O(log N).
"""

from __future__ import annotations

import sys
from collections.abc import Sequence

PISO = 1 << 60  # capacidad "infinita" de la posicion 0: el excedente se pierde


class ArbolDeBarriles:
    """Segment tree con lazy que sabe llenar con desborde y vaciar rangos."""

    def __init__(self, capacidades: Sequence[int]):
        cantidad = len(capacidades)
        self.cantidad = cantidad
        lar = 1
        while lar < cantidad + 1:  # +1 por el piso, que vive en la posicion 0
            lar *= 2
        self.lar = lar

        self.cap = [0] * (2 * lar)
        self.suma = [0] * (2 * lar)
        self.lz_borrar = [False] * (2 * lar)
        self.lz_llenar = [0] * (2 * lar)

        self.cap[lar] = PISO
        for i, capacidad in enumerate(capacidades):
            self.cap[lar + i + 1] = capacidad
        for i in range(lar - 1, 0, -1):
            self.cap[i] = self.cap[2 * i] + self.cap[2 * i + 1]

    # ------------------------------------------------------------------ #
    # Mecanica del lazy
    # ------------------------------------------------------------------ #

    def _total(self, i: int) -> int:
        """Cuanto malbec hay en el subarbol `i`, contando su lazy pendiente."""
        if self.lz_borrar[i]:
            return self.lz_llenar[i]
        return self.lz_llenar[i] + self.suma[i]

    def _aplicar(self, i: int, borrar: bool, litros: int) -> None:
        """Compone el lazy `(borrar, litros)` arriba del que ya tenia `i`."""
        if borrar:
            self.lz_borrar[i] = True
            self.lz_llenar[i] = litros
        else:
            self.lz_llenar[i] += litros

    def _bajar(self, i: int) -> None:
        """Reparte el lazy de `i` entre sus hijos: primero llena el derecho."""
        izq, der = 2 * i, 2 * i + 1
        borrar, litros = self.lz_borrar[i], self.lz_llenar[i]

        libre_der = self.cap[der] if borrar else self.cap[der] - self._total(der)
        al_der = min(litros, libre_der)
        self._aplicar(der, borrar, al_der)
        self._aplicar(izq, borrar, litros - al_der)

        self.lz_borrar[i] = False
        self.lz_llenar[i] = 0
        self.suma[i] = self._total(izq) + self._total(der)

    # ------------------------------------------------------------------ #
    # Operaciones
    # ------------------------------------------------------------------ #

    def _actualizar(
        self, borrar: bool, resto: int, desde: int, hasta: int, i: int, l: int, r: int
    ) -> int:
        """Aplica la operacion en [desde, hasta) y devuelve los litros que sobran."""
        if desde <= l and r <= hasta:
            libre = self.cap[i] if borrar else self.cap[i] - self._total(i)
            entran = min(libre, resto)
            self._aplicar(i, borrar, entran)
            return resto - entran
        if desde >= r or l >= hasta:
            return resto

        self._bajar(i)
        medio = (l + r) // 2
        # Primero el hijo derecho (el lado de la cumbre): el malbec baja.
        resto = self._actualizar(borrar, resto, desde, hasta, 2 * i + 1, medio, r)
        resto = self._actualizar(borrar, resto, desde, hasta, 2 * i, l, medio)
        self.suma[i] = self._total(2 * i) + self._total(2 * i + 1)
        return resto

    def _sumar(self, desde: int, hasta: int, i: int, l: int, r: int) -> int:
        if desde <= l and r <= hasta:
            return self._total(i)
        if desde >= r or l >= hasta:
            return 0
        self._bajar(i)
        medio = (l + r) // 2
        return self._sumar(desde, hasta, 2 * i, l, medio) + self._sumar(
            desde, hasta, 2 * i + 1, medio, r
        )

    def depositar(self, barril: int, litros: int) -> None:
        """Echa `litros` en `barril`; el excedente baja hacia el barril 1 y el piso."""
        self._actualizar(False, litros, 0, barril + 1, 1, 0, self.lar)

    def tomar(self, izq: int, der: int) -> int:
        """El enologo se lleva todo lo de los barriles `izq..der` y los deja vacios."""
        total = self._sumar(izq, der + 1, 1, 0, self.lar)
        self._actualizar(True, 0, izq, der + 1, 1, 0, self.lar)
        return total

    def contenidos(self) -> list[int]:
        """Cuanto hay en cada barril 1..N (solo para inspeccionar/animar)."""
        return [
            self._sumar(i, i + 1, 1, 0, self.lar) for i in range(1, self.cantidad + 1)
        ]


def resolver(
    capacidades: Sequence[int], operaciones: Sequence[tuple[int, int, int]]
) -> list[int]:
    arbol = ArbolDeBarriles(capacidades)
    respuestas: list[int] = []
    for tipo, a, b in operaciones:
        if tipo == 1:
            arbol.depositar(a, b)
        else:
            respuestas.append(arbol.tomar(a, b))
    return respuestas


def main() -> None:
    datos = sys.stdin.buffer.read().split()
    pos = 0
    n = int(datos[pos])
    m = int(datos[pos + 1])
    pos += 2
    capacidades = [int(x) for x in datos[pos : pos + n]]
    pos += n

    operaciones: list[tuple[int, int, int]] = []
    for _ in range(m):
        operaciones.append(
            (int(datos[pos]), int(datos[pos + 1]), int(datos[pos + 2]))
        )
        pos += 3

    sys.stdout.write("\n".join(str(x) for x in resolver(capacidades, operaciones)))
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
