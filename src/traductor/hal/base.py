"""Interfaces de hardware. Para soportar un componente nuevo, implementa la clase en hal/."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import numpy as np

from ..events import BusEventos


class AudioIn(ABC):
    frecuencia: int = 16000

    @abstractmethod
    def iniciar(self) -> None:
        """Empieza a grabar (al pulsar PTT)."""

    @abstractmethod
    def detener(self) -> np.ndarray:
        """Termina de grabar y devuelve audio mono float32 en [-1, 1] a `frecuencia` Hz."""

    def nivel(self) -> float:
        """Nivel RMS actual 0..1 (para diagnóstico)."""
        return 0.0


class AudioOut(ABC):
    volumen: float = 0.8

    @abstractmethod
    def reproducir(self, audio: np.ndarray, frecuencia: int) -> None:
        """Reproduce audio mono float32 y espera a que termine."""


class Pantalla(ABC):
    @abstractmethod
    def estado(self, texto: str) -> None:
        """Escuchando / Traduciendo / Hablando / errores."""

    @abstractmethod
    def mostrar(self, original: str, traduccion: str, nota: str = "") -> None:
        """Muestra el texto reconocido y su traducción."""

    def preguntar(self, pregunta: str) -> str:
        """Pide un dato al usuario (primer arranque, menú)."""
        raise NotImplementedError


class Botones(ABC):
    @abstractmethod
    def conectar(self, bus: BusEventos) -> None:
        """Empieza a publicar eventos en el bus."""

    def cerrar(self) -> None:
        pass


class LedEstado:
    def encender(self) -> None:
        pass

    def apagar(self) -> None:
        pass


@dataclass
class Hardware:
    plataforma: str
    audio_in: AudioIn
    audio_out: AudioOut
    pantalla: Pantalla
    botones: Botones
    led: LedEstado = field(default_factory=LedEstado)
