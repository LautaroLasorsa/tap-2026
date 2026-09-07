#!/usr/bin/env python3
"""Renderiza las animaciones (Manim) de las soluciones del TAP 2026.

Cada problema resuelto tiene, en su propia carpeta, la traduccion a Python de
la solucion (`solucion.py`) y la animacion que la explica (`animacion.py`, con
una escena llamada `Problema<letra>`). Este script las renderiza todas.

Los videos NO se versionan: quedan en `media/videos/animacion/<calidad>/` y se
regeneran corriendo esto de nuevo.

Uso:
    python renderizar_animaciones.py                 # todas, en 1080p60
    python renderizar_animaciones.py -b              # todas, borrador 480p15
    python renderizar_animaciones.py A B N           # solo esos problemas
    python renderizar_animaciones.py --verificar     # solo chequea las
                                                     # traducciones, sin render

No necesita dependencias: se apoya en `uv`, que arma el entorno solo.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

# Los 10 problemas resueltos en el contest (los que tienen carpeta en el repo).
PROBLEMAS = ["A", "B", "C", "F", "I", "J", "K", "L", "M", "N"]

CALIDADES = {"borrador": ("-ql", "480p15"), "final": ("-qh", "1080p60")}

# Los binarios de referencia van bajo `media/`, que ya esta en .gitignore.
DIR_REFERENCIA = RAIZ / "media" / "_referencia_cpp"


def uv_disponible() -> bool:
    return shutil.which("uv") is not None


def correr(comando: list[str]) -> int:
    """Corre un comando mostrando su salida en vivo y devuelve el codigo."""
    return subprocess.call(comando, cwd=RAIZ)


def compilar_referencia(letra: str) -> Path | None:
    """Compila la solucion original en C++ para usarla como fuente de verdad.

    No se usan los `.exe` que quedaron del contest: estan desactualizados (por
    ejemplo `A.exe` todavia imprime una linea de DBG que ya no esta en el
    fuente). Se compila de nuevo desde el `.cpp`, que es lo que el repo
    versiona.
    """
    fuente = RAIZ / letra / f"{letra}.cpp"
    if not fuente.exists() or shutil.which("g++") is None:
        return None
    binario = DIR_REFERENCIA / f"{letra}.exe"
    DIR_REFERENCIA.mkdir(parents=True, exist_ok=True)
    compilacion = subprocess.run(
        ["g++", "-O2", "-std=c++17", "-o", str(binario), str(fuente)],
        cwd=RAIZ, capture_output=True,
    )
    if compilacion.returncode != 0:
        print(f"  {letra}: no compila el C++ de referencia")
        print(compilacion.stderr.decode(errors="replace"))
        return None
    return binario


def verificar_traduccion(letra: str) -> bool:
    """Compara la traduccion a Python contra la solucion original en C++.

    Se comparan las salidas token a token en cada `.in` de la carpeta. Si no
    hay compilador a mano, se comprueba al menos que el Python corra sin
    explotar en todos los casos.
    """
    carpeta = RAIZ / letra
    solucion = carpeta / "solucion.py"
    if not solucion.exists():
        print(f"  {letra}: sin solucion.py, se saltea")
        return False

    referencia = compilar_referencia(letra)
    casos = sorted(carpeta.glob(f"{letra}*.in"))
    if not casos:
        print(f"  {letra}: sin casos de ejemplo")
        return False

    ok = True
    for caso in casos:
        entrada = caso.read_bytes()
        mio = subprocess.run(
            ["uv", "run", "python", str(solucion)],
            cwd=RAIZ, input=entrada, capture_output=True,
        )
        if mio.returncode != 0:
            print(f"  {letra}/{caso.name}: la traduccion fallo")
            print(mio.stderr.decode(errors="replace"))
            ok = False
            continue
        if referencia is None:
            continue
        suyo = subprocess.run(
            [str(referencia)], cwd=RAIZ, input=entrada, capture_output=True
        )
        if mio.stdout.split() != suyo.stdout.split():
            print(f"  {letra}/{caso.name}: NO coincide con {letra}.cpp")
            print(f"    python: {mio.stdout.decode(errors='replace')!r}")
            print(f"    c++   : {suyo.stdout.decode(errors='replace')!r}")
            ok = False

    detalle = "ok" if ok else "CON DIFERENCIAS"
    if referencia is None:
        detalle += " (sin comparar contra C++: falta g++)"
    print(f"  {letra}: {detalle} ({len(casos)} casos)")
    return ok


def renderizar(letra: str, bandera: str) -> bool:
    guion = RAIZ / letra / "animacion.py"
    if not guion.exists():
        print(f"  {letra}: sin animacion.py, se saltea")
        return False
    comando = [
        "uv", "run", "manim", "render", bandera, "--disable_caching",
        str(guion.relative_to(RAIZ)).replace("\\", "/"), f"Problema{letra}",
    ]
    return correr(comando) == 0


def main() -> int:
    partes = argparse.ArgumentParser(
        description="Renderiza las animaciones de las soluciones del TAP 2026."
    )
    partes.add_argument(
        "problemas", nargs="*", metavar="LETRA",
        help=f"problemas a procesar (por omision, todos: {' '.join(PROBLEMAS)})",
    )
    partes.add_argument(
        "-b", "--borrador", action="store_true",
        help="render rapido en 480p15 en vez de 1080p60",
    )
    partes.add_argument(
        "--verificar", action="store_true",
        help="solo verificar las traducciones a Python, sin renderizar",
    )
    args = partes.parse_args()

    if not uv_disponible():
        print("Falta `uv` en el PATH: https://docs.astral.sh/uv/", file=sys.stderr)
        return 2

    pedidos = [p.upper() for p in args.problemas] or PROBLEMAS
    desconocidos = [p for p in pedidos if p not in PROBLEMAS]
    if desconocidos:
        print(f"Problemas desconocidos: {' '.join(desconocidos)}", file=sys.stderr)
        print(f"Los resueltos son: {' '.join(PROBLEMAS)}", file=sys.stderr)
        return 2

    print("Verificando las traducciones a Python contra las soluciones en C++")
    verificados = {letra: verificar_traduccion(letra) for letra in pedidos}
    if args.verificar:
        return 0 if all(verificados.values()) else 1

    bandera, calidad = CALIDADES["borrador" if args.borrador else "final"]
    print(f"\nRenderizando {len(pedidos)} animacion(es) en {calidad}")
    fallidos = []
    for numero, letra in enumerate(pedidos, start=1):
        print(f"\n--- [{numero}/{len(pedidos)}] Problema {letra} ---")
        arranque = time.monotonic()
        if renderizar(letra, bandera):
            print(f"  listo en {time.monotonic() - arranque:.0f} s")
        else:
            fallidos.append(letra)

    salida = RAIZ / "media" / "videos" / "animacion" / calidad
    print(f"\nVideos en {salida}")
    if fallidos:
        print(f"Fallaron: {' '.join(fallidos)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
