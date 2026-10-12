"""Texto a voz con el ejecutable de Piper. La voz de cada idioma es una ruta en config."""

from __future__ import annotations

import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from .config import Config


def leer_wav(ruta: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(ruta), "rb") as w:
        frecuencia = w.getframerate()
        datos = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        if w.getnchannels() > 1:
            datos = datos.reshape(-1, w.getnchannels())[:, 0]
    return datos.astype(np.float32) / 32768.0, frecuencia


class Piper:
    def __init__(self, cfg: Config):
        self.ejecutable = cfg.modelo("tts", "ejecutable")
        self.voz = cfg.modelo("tts", "voces", cfg.idioma_destino)

    def sintetizar(self, texto: str) -> tuple[np.ndarray, int]:
        with tempfile.TemporaryDirectory() as tmp:
            salida = Path(tmp) / "voz.wav"
            r = subprocess.run(
                [self.ejecutable, "--model", self.voz, "--output_file", str(salida)],
                input=texto, capture_output=True, text=True, encoding="utf-8", timeout=60,
            )
            if r.returncode != 0:
                raise RuntimeError(f"Piper falló: {r.stderr.strip()[-300:]}")
            return leer_wav(salida)
