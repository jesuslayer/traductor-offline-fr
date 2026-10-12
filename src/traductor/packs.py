"""Gestor de paquetes descargables (idiomas, voces, modelos).

No trae ninguna URL por defecto: el usuario rellena config/manifest.json con los modelos
que elija. Cada descarga se verifica con SHA-256 antes de instalarse.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import urllib.request
from pathlib import Path

from .config import CONFIG_DIR, RAIZ

RUTA_MANIFEST = CONFIG_DIR / "manifest.json"


class ErrorPaquete(RuntimeError):
    pass


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def cargar_manifest(ruta: Path = RUTA_MANIFEST) -> list[dict]:
    if not ruta.exists():
        return []
    return json.loads(ruta.read_text(encoding="utf-8")).get("paquetes", [])


def ruta_destino(paquete: dict, raiz: Path = RAIZ) -> Path:
    destino = (raiz / paquete["destino"]).resolve()
    if raiz.resolve() not in destino.parents:
        raise ErrorPaquete(f"destino fuera del proyecto: {paquete['destino']}")
    return destino


def instalado(paquete: dict, raiz: Path = RAIZ) -> bool:
    return ruta_destino(paquete, raiz).exists()


def descargar(paquete: dict, raiz: Path = RAIZ, progreso=None) -> Path:
    url, esperado = paquete.get("url", ""), paquete.get("sha256", "").lower()
    if not url or not esperado:
        raise ErrorPaquete(f"el paquete '{paquete.get('id')}' necesita 'url' y 'sha256' en el manifest")
    if not url.startswith(("https://", "file://")):
        raise ErrorPaquete("solo se permiten URLs https:// (o file:// para pruebas)")

    destino = ruta_destino(paquete, raiz)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(delete=False, dir=destino.parent, suffix=".parcial") as tmp:
        tmp_path = Path(tmp.name)
        with urllib.request.urlopen(url, timeout=60) as r:  # noqa: S310 (esquema validado arriba)
            total = int(r.headers.get("Content-Length") or 0)
            leido = 0
            for bloque in iter(lambda: r.read(1 << 20), b""):
                tmp.write(bloque)
                leido += len(bloque)
                if progreso:
                    progreso(leido, total)
    try:
        real = sha256(tmp_path)
        if real != esperado:
            raise ErrorPaquete(f"SHA-256 no coincide para '{paquete.get('id')}': {real}")
        shutil.move(str(tmp_path), destino)
    finally:
        tmp_path.unlink(missing_ok=True)
    return destino


def borrar(paquete: dict, raiz: Path = RAIZ) -> None:
    destino = ruta_destino(paquete, raiz)
    if destino.is_dir():
        shutil.rmtree(destino)
    else:
        destino.unlink(missing_ok=True)
