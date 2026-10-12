"""Capa de abstracción de hardware: la lógica del traductor solo habla con estas interfaces."""

from .base import AudioIn, AudioOut, Botones, Hardware, LedEstado, Pantalla

__all__ = ["AudioIn", "AudioOut", "Botones", "Hardware", "LedEstado", "Pantalla"]
