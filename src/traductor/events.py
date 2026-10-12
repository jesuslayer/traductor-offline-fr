"""Eventos comunes: el teclado del PC y los GPIO de la Pi generan exactamente los mismos."""

from __future__ import annotations

import queue
from enum import Enum, auto


class Evento(Enum):
    PTT_DOWN = auto()
    PTT_UP = auto()
    MENU = auto()
    VOL_UP = auto()
    VOL_DOWN = auto()
    SALIR = auto()


class BusEventos:
    def __init__(self) -> None:
        self._cola: queue.Queue[Evento] = queue.Queue()

    def publicar(self, evento: Evento) -> None:
        self._cola.put(evento)

    def esperar(self, timeout: float | None = None) -> Evento | None:
        try:
            return self._cola.get(timeout=timeout)
        except queue.Empty:
            return None
