#!/usr/bin/env python3
"""Lista / descarga / borra los paquetes definidos en config/manifest.json.

Uso: python scripts/gestor_paquetes.py lista
     python scripts/gestor_paquetes.py descargar <id>
     python scripts/gestor_paquetes.py borrar <id>
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from traductor import packs  # noqa: E402


def main(argv: list[str]) -> int:
    paquetes = {p["id"]: p for p in packs.cargar_manifest()}
    if not paquetes:
        print("No hay config/manifest.json. Copia config/manifest.example.json y rellénalo.")
        return 1
    accion = argv[0] if argv else "lista"
    if accion == "lista":
        for pid, p in paquetes.items():
            print(f"  [{'x' if packs.instalado(p) else ' '}] {pid:<20} {p.get('tipo', '')}")
        return 0
    if len(argv) < 2 or argv[1] not in paquetes:
        print(f"Indica un id válido: {', '.join(paquetes)}")
        return 1
    p = paquetes[argv[1]]
    if accion == "descargar":
        def progreso(leido, total):
            print(f"\r  {leido / 1e6:.1f} / {total / 1e6:.1f} MB", end="", flush=True)
        destino = packs.descargar(p, progreso=progreso)
        print(f"\n  Instalado y verificado (SHA-256): {destino.name}")
    elif accion == "borrar":
        packs.borrar(p)
        print("  Borrado.")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
