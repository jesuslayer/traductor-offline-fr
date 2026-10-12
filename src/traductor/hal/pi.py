"""Hardware de Raspberry Pi: botones y LED por GPIO (gpiozero). Pines en config/hardware.yaml."""

from __future__ import annotations

from ..events import BusEventos, Evento
from .base import Botones, LedEstado


class BotonesGpio(Botones):
    def __init__(self, pines: dict):
        self.pines = pines
        self._botones = []

    def conectar(self, bus: BusEventos) -> None:
        from gpiozero import Button  # solo existe en la Pi

        def boton(clave, al_pulsar, al_soltar=None):
            pin = self.pines.get(clave)
            if pin is None:
                return
            b = Button(pin, pull_up=True, bounce_time=0.03)
            b.when_pressed = lambda: bus.publicar(al_pulsar)
            if al_soltar:
                b.when_released = lambda: bus.publicar(al_soltar)
            self._botones.append(b)

        boton("ptt", Evento.PTT_DOWN, Evento.PTT_UP)
        boton("menu", Evento.MENU)
        boton("vol_mas", Evento.VOL_UP)
        boton("vol_menos", Evento.VOL_DOWN)

    def cerrar(self) -> None:
        for b in self._botones:
            b.close()


class LedGpio(LedEstado):
    def __init__(self, pin: int):
        from gpiozero import LED

        self._led = LED(pin)

    def encender(self) -> None:
        self._led.on()

    def apagar(self) -> None:
        self._led.off()
