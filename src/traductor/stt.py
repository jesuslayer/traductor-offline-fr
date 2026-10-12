"""Voz a texto con el ejecutable de whisper.cpp. Ruta del ejecutable y del modelo en config."""

from __future__ import annotations

import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from .config import Config


def guardar_wav(audio: np.ndarray, frecuencia: int, ruta: Path) -> None:
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2")
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(frecuencia)
        w.writeframes(pcm.tobytes())


class WhisperCpp:
    def __init__(self, cfg: Config):
        self.ejecutable = cfg.modelo("stt", "ejecutable")
        self.modelo = cfg.modelo("stt", "modelo")
        self.hilos = int(cfg.opcion("stt", "hilos", defecto=4))

    def transcribir(self, audio: np.ndarray, frecuencia: int, idioma: str) -> str:
        if audio.size < frecuencia * 0.3:  # < 0.3 s: nada que reconocer
            return ""
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "frase.wav"
            guardar_wav(audio, frecuencia, wav)
            r = subprocess.run(
                [self.ejecutable, "-m", self.modelo, "-f", str(wav), "-l", idioma,
                 "-t", str(self.hilos), "-nt", "-np"],
                capture_output=True, text=True, encoding="utf-8", timeout=60,
            )
        if r.returncode != 0:
            raise RuntimeError(f"whisper.cpp falló: {r.stderr.strip()[-300:]}")
        return " ".join(l.strip() for l in r.stdout.splitlines() if l.strip())
