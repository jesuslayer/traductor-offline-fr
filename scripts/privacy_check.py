#!/usr/bin/env python3
"""Bloquea commits que contengan datos personales. Se instala como hook con install_hooks.py.

No guarda ningún dato personal: en cada ejecución lee tu usuario del sistema y tu
nombre/correo *globales* de git y busca que no aparezcan en lo que vas a subir.
Revisa también: rutas de carpetas personales, correos, tokens y archivos de audio/modelos.

Uso:  python scripts/privacy_check.py            (archivos en stage)
      python scripts/privacy_check.py --todo     (todos los archivos versionados)
"""

from __future__ import annotations

import os
import re
import subprocess
import sys

EXTENSIONES_PROHIBIDAS = (".wav", ".mp3", ".flac", ".ogg", ".gguf", ".onnx", ".bin", ".pt",
                          ".safetensors", ".log", ".env")
ARCHIVOS_PROHIBIDOS = ("config/config.json", "config/hardware.yaml", "config/manifest.json")
PERMITIDOS = ("tests/data/",)

PATRONES = [
    ("ruta personal de Windows", re.compile(r"[A-Za-z]:[\\/]{1,2}Users[\\/]{1,2}[^\\/\s\"']+", re.I)),
    ("ruta personal de Linux/Mac", re.compile(r"/(?:home|Users)/(?!pi/)[a-z0-9_.-]+/", re.I)),
    ("correo electrónico", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("token de GitHub", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
    ("token de API", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})")),
    ("clave privada", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]
CORREOS_OK = re.compile(r"@(users\.noreply\.github\.com|example\.(com|org)|anthropic\.com)$", re.I)


def _git(*args: str) -> str:
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else ""


def datos_personales() -> list[str]:
    """Valores sensibles del equipo actual (se leen en tiempo de ejecución, nunca se guardan)."""
    valores = {
        os.environ.get("USERNAME", ""), os.environ.get("USER", ""),
        _git("config", "--global", "user.name"), _git("config", "--global", "user.email"),
        os.path.expanduser("~"),
    }
    email = _git("config", "--global", "user.email")
    if "@" in email:
        valores.add(email.split("@")[0])
    genericos = {"", "root", "pi", "user", "admin", "runner", "~"}
    return sorted(v for v in valores if v and v.lower() not in genericos and len(v) >= 4)


def revisar_texto(nombre: str, texto: str, personales: list[str]) -> list[str]:
    problemas = []
    for n, linea in enumerate(texto.splitlines(), 1):
        for etiqueta, patron in PATRONES:
            for m in patron.finditer(linea):
                if etiqueta == "correo electrónico" and CORREOS_OK.search(m.group()):
                    continue
                problemas.append(f"{nombre}:{n}: {etiqueta}")
        bajo = linea.lower()
        for v in personales:
            if re.search(r"(?<![a-z0-9])" + re.escape(v.lower()) + r"(?![a-z0-9])", bajo):
                problemas.append(f"{nombre}:{n}: dato personal de este equipo")
    return problemas


def revisar_identidad() -> list[str]:
    local, global_ = _git("config", "user.email"), _git("config", "--global", "user.email")
    if global_ and local == global_:
        return ["identidad git: este repo usa tu correo global; usa uno anónimo "
                "(git config user.email <usuario>@users.noreply.github.com)"]
    return []


def archivos(todo: bool) -> list[str]:
    salida = _git("ls-files") if todo else _git("diff", "--cached", "--name-only", "--diff-filter=ACMR")
    return [a for a in salida.splitlines() if a]


def contenido(ruta: str, todo: bool) -> str | None:
    if todo:
        try:
            datos = open(ruta, "rb").read()
        except OSError:
            return None
    else:
        r = subprocess.run(["git", "show", f":{ruta}"], capture_output=True)
        datos = r.stdout
    if b"\0" in datos[:8000]:
        return None  # binario
    return datos.decode("utf-8", errors="ignore")


def main(argv: list[str]) -> int:
    todo = "--todo" in argv
    personales = datos_personales()
    problemas = revisar_identidad()
    for ruta in archivos(todo):
        if ruta.startswith(PERMITIDOS):
            continue
        if ruta.lower().endswith(EXTENSIONES_PROHIBIDAS) or ruta in ARCHIVOS_PROHIBIDOS:
            problemas.append(f"{ruta}: archivo privado o pesado (audio/modelo/config local)")
            continue
        texto = contenido(ruta, todo)
        if texto is not None:
            problemas += revisar_texto(ruta, texto, personales)

    if problemas:
        print("privacy_check: se encontró información que no debe publicarse:")
        for p in problemas:
            print("  -", p)
        print("Corrige esos archivos (o sácalos del commit) y vuelve a intentarlo.")
        return 1
    print("privacy_check: OK, no se encontraron datos personales.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
