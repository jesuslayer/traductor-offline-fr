"""Audio con sounddevice (PortAudio). Sirve en PC y en la Pi (ALSA por debajo)."""

from __future__ import annotations

import threading

import numpy as np

from .base import AudioIn, AudioOut


def buscar_dispositivo(nombre: str | None, tipo: str) -> int | None:
    """Busca un dispositivo por parte de su nombre (más estable que el número de tarjeta)."""
    if not nombre:
        return None
    import sounddevice as sd

    clave = "max_input_channels" if tipo == "input" else "max_output_channels"
    for i, d in enumerate(sd.query_devices()):
        if nombre.lower() in d["name"].lower() and d[clave] > 0:
            return i
    raise RuntimeError(f"No se encontró el dispositivo de audio '{nombre}' ({tipo}). "
                       "Ejecuta scripts/check_hardware.py para ver la lista.")


class MicSounddevice(AudioIn):
    def __init__(self, frecuencia: int = 16000, dispositivo: str | None = None):
        self.frecuencia = frecuencia
        self._disp = buscar_dispositivo(dispositivo, "input")
        self._bloques: list[np.ndarray] = []
        self._lock = threading.Lock()
        self._stream = None
        self._rms = 0.0

    def _callback(self, datos, frames, tiempo, status):  # noqa: ARG002
        mono = datos[:, 0].copy()
        self._rms = float(np.sqrt(np.mean(mono ** 2))) if len(mono) else 0.0
        with self._lock:
            self._bloques.append(mono)

    def iniciar(self) -> None:
        import sounddevice as sd

        with self._lock:
            self._bloques = []
        self._stream = sd.InputStream(samplerate=self.frecuencia, channels=1, dtype="float32",
                                      device=self._disp, callback=self._callback)
        self._stream.start()

    def detener(self) -> np.ndarray:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None
        with self._lock:
            bloques, self._bloques = self._bloques, []
        return np.concatenate(bloques) if bloques else np.zeros(0, dtype=np.float32)

    def nivel(self) -> float:
        return min(1.0, self._rms * 10)


class ParlanteSounddevice(AudioOut):
    def __init__(self, dispositivo: str | None = None, volumen: float = 0.8):
        self._disp = buscar_dispositivo(dispositivo, "output")
        self.volumen = volumen

    def reproducir(self, audio: np.ndarray, frecuencia: int) -> None:
        import sounddevice as sd

        if audio.size == 0:
            return
        sd.play(np.clip(audio * self.volumen, -1, 1), frecuencia, device=self._disp)
        sd.wait()
