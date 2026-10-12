"""Hardware de PC para el prototipo: la consola hace de pantalla y de botones.

Teclas (escribe y pulsa Enter):  Enter = empezar/terminar de hablar,  m = menú,
+ / - = volumen,  q = salir
"""

from __future__ import annotations

import queue
import threading

from ..events import BusEventos, Evento
from .base import Botones, Pantalla

TECLAS = {"m": Evento.MENU, "+": Evento.VOL_UP, "-": Evento.VOL_DOWN, "q": Evento.SALIR}


class ConsolaPC(Pantalla, Botones):
    """Un solo lector de la consola: si hay una pregunta pendiente, la línea es la respuesta;
    si no, se convierte en evento. Así el menú y el botón PTT no compiten por `input()`."""

    def __init__(self, entrada=input):
        self._entrada = entrada
        self._hablando = False
        self._conectado = False
        self._esperando_respuesta = threading.Event()
        self._respuestas: queue.Queue[str] = queue.Queue()

    # --- Pantalla ---------------------------------------------------------
    def estado(self, texto: str) -> None:
        print(f"[{texto}]", flush=True)

    def mostrar(self, original: str, traduccion: str, nota: str = "") -> None:
        print(f"  Tú : {original}\n  FR : {traduccion}" + (f"\n       ({nota})" if nota else ""),
              flush=True)

    def preguntar(self, pregunta: str) -> str:
        print(pregunta, end=" ", flush=True)
        if not self._conectado:
            return self._entrada().strip()
        self._esperando_respuesta.set()
        try:
            return self._respuestas.get().strip()
        finally:
            self._esperando_respuesta.clear()

    # --- Botones ----------------------------------------------------------
    def traducir_linea(self, linea: str) -> Evento | None:
        linea = linea.strip().lower()
        if linea in TECLAS:
            return TECLAS[linea]
        if linea == "":
            self._hablando = not self._hablando
            return Evento.PTT_DOWN if self._hablando else Evento.PTT_UP
        return None

    def conectar(self, bus: BusEventos) -> None:
        self._conectado = True

        def bucle():
            while True:
                try:
                    linea = self._entrada()
                except EOFError:
                    bus.publicar(Evento.SALIR)
                    return
                if self._esperando_respuesta.is_set():
                    self._respuestas.put(linea)
                    continue
                evento = self.traducir_linea(linea)
                if evento:
                    bus.publicar(evento)
                    if evento is Evento.SALIR:
                        return

        threading.Thread(target=bucle, daemon=True, name="consola").start()
