"""Une las etapas: audio -> texto -> traducción -> voz, midiendo el tiempo de cada una."""

from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import dataclass, field

import numpy as np

from .hal.base import AudioOut, Pantalla


@dataclass
class Resultado:
    original: str = ""
    traduccion: str = ""
    tiempos: dict[str, float] = field(default_factory=dict)

    @property
    def total(self) -> float:
        return sum(self.tiempos.values())


class Pipeline:
    def __init__(self, stt, traductor, tts, pantalla: Pantalla, parlante: AudioOut,
                 origen: str, destino: str, refinador=None, contexto_frases: int = 4):
        self.stt, self.traductor, self.tts = stt, traductor, tts
        self.refinador = refinador
        self.pantalla, self.parlante = pantalla, parlante
        self.origen, self.destino = origen, destino
        self.historial: deque[tuple[str, str]] = deque(maxlen=contexto_frases)
        self._hilo_refino: threading.Thread | None = None
        self._lock = threading.Lock()

    def procesar(self, audio: np.ndarray, frecuencia: int) -> Resultado:
        res = Resultado()

        t = time.perf_counter()
        self.pantalla.estado("Reconociendo…")
        res.original = self.stt.transcribir(audio, frecuencia, self.origen)
        res.tiempos["stt"] = time.perf_counter() - t
        if not res.original:
            self.pantalla.estado("No se entendió, intenta de nuevo")
            return res

        t = time.perf_counter()
        self.pantalla.estado("Traduciendo…")
        contexto = list(self.historial)
        res.traduccion = self.traductor.traducir(res.original, self.origen, self.destino, contexto)
        res.tiempos["traduccion"] = time.perf_counter() - t
        self.pantalla.mostrar(res.original, res.traduccion)

        t = time.perf_counter()
        voz, f = self.tts.sintetizar(res.traduccion)
        res.tiempos["tts"] = time.perf_counter() - t

        with self._lock:
            self.historial.append((res.original, res.traduccion))
        if self.refinador is not None:  # modo híbrido: mejora el texto mientras suena el audio
            self._hilo_refino = threading.Thread(
                target=self._refinar, args=(res.original, contexto), daemon=True)
            self._hilo_refino.start()

        self.pantalla.estado("Hablando…")
        self.parlante.reproducir(voz, f)
        return res

    def _refinar(self, original: str, contexto: list[tuple[str, str]]) -> None:
        try:
            mejor = self.refinador.traducir(original, self.origen, self.destino, contexto)
        except Exception as e:  # el refinado nunca debe tumbar la traducción principal
            self.pantalla.estado(f"Refinado no disponible: {e}")
            return
        if mejor:
            self.pantalla.mostrar(original, mejor, nota="versión mejorada por el LLM")
            with self._lock:
                if self.historial and self.historial[-1][0] == original:
                    self.historial[-1] = (original, mejor)

    def esperar_refinado(self, timeout: float | None = None) -> None:
        if self._hilo_refino is not None:
            self._hilo_refino.join(timeout)
