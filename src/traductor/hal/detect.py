"""Elige el hardware según la plataforma y config/hardware.yaml."""

from __future__ import annotations

from pathlib import Path

import yaml

from ..config import CONFIG_DIR
from .audio_sd import MicSounddevice, ParlanteSounddevice
from .base import Hardware, LedEstado
from .pc import ConsolaPC

RUTA_HARDWARE = CONFIG_DIR / "hardware.yaml"
RUTA_HARDWARE_EJEMPLO = CONFIG_DIR / "hardware.example.yaml"


def es_raspberry_pi(ruta_modelo: Path = Path("/proc/device-tree/model")) -> bool:
    try:
        return "raspberry pi" in ruta_modelo.read_text(errors="ignore").lower()
    except OSError:
        return False


def cargar_perfil(ruta: Path = RUTA_HARDWARE) -> dict:
    fuente = ruta if ruta.exists() else RUTA_HARDWARE_EJEMPLO
    return yaml.safe_load(fuente.read_text(encoding="utf-8")) or {}


def plataforma(perfil: dict) -> str:
    p = perfil.get("plataforma", "auto")
    if p == "auto":
        return "pi" if es_raspberry_pi() else "pc"
    if p not in ("pc", "pi"):
        raise ValueError(f"plataforma inválida en hardware.yaml: {p!r}")
    return p


def crear_hardware(perfil: dict | None = None) -> Hardware:
    perfil = perfil if perfil is not None else cargar_perfil()
    audio = perfil.get("audio", {})
    plat = plataforma(perfil)
    mic = MicSounddevice(audio.get("frecuencia", 16000), audio.get("mic"))
    parlante = ParlanteSounddevice(audio.get("parlante"))
    consola = ConsolaPC()

    if plat == "pi":
        from .pi import BotonesGpio, LedGpio

        gpio = perfil.get("gpio", {})
        led = LedGpio(gpio["led"]) if gpio.get("led") is not None else LedEstado()
        return Hardware("pi", mic, parlante, consola, BotonesGpio(gpio), led)

    return Hardware("pc", mic, parlante, consola, consola)
