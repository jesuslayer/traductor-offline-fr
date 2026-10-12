"""Punto de entrada: `python -m traductor` o `traductor`."""

from __future__ import annotations

import sys

from .config import Config, ModeloNoConfigurado
from .events import BusEventos, Evento
from .hal.detect import crear_hardware
from .pipeline import Pipeline


def configurar_idioma(cfg: Config, pantalla) -> None:
    while True:
        codigo = pantalla.preguntar("¿Cuál es tu idioma principal? (código ISO, ej. es, en, pt):")
        try:
            cfg.idioma_origen = codigo
            cfg.guardar()
            return
        except ValueError as e:
            pantalla.estado(str(e))


def menu(cfg: Config, pantalla) -> bool:
    """Devuelve True si cambió algo que obliga a recargar los motores."""
    op = pantalla.preguntar(f"Menú — 1) idioma principal [{cfg.idioma_origen}]  "
                            f"2) modo [{cfg.modo}]  Enter) volver:")
    if op == "1":
        configurar_idioma(cfg, pantalla)
        return True
    if op == "2":
        try:
            cfg.modo = pantalla.preguntar("Modo (rapido / calidad / hibrido):")
            cfg.guardar()
            return True
        except ValueError as e:
            pantalla.estado(str(e))
    return False


def crear_pipeline(cfg: Config, hw) -> Pipeline:
    from .stt import WhisperCpp
    from .translate import crear_traductores
    from .tts import Piper

    traductor, refinador = crear_traductores(cfg)
    return Pipeline(WhisperCpp(cfg), traductor, Piper(cfg), hw.pantalla, hw.audio_out,
                    cfg.idioma_origen, cfg.idioma_destino, refinador, cfg.contexto_frases)


def main() -> int:
    cfg = Config.cargar()
    hw = crear_hardware()
    if not cfg.idioma_origen:
        configurar_idioma(cfg, hw.pantalla)

    try:
        pipeline = crear_pipeline(cfg, hw)
    except ModeloNoConfigurado as e:
        hw.pantalla.estado(str(e))
        return 2

    bus = BusEventos()
    hw.botones.conectar(bus)
    hw.pantalla.estado(f"Listo ({cfg.idioma_origen} → {cfg.idioma_destino}, modo {cfg.modo}). "
                       "Pulsa para hablar.")
    try:
        while True:
            ev = bus.esperar()
            if ev is Evento.SALIR:
                return 0
            if ev is Evento.PTT_DOWN:
                hw.led.encender()
                hw.audio_in.iniciar()
                hw.pantalla.estado("Escuchando… (suelta / Enter para terminar)")
            elif ev is Evento.PTT_UP:
                audio = hw.audio_in.detener()
                hw.led.apagar()
                r = pipeline.procesar(audio, hw.audio_in.frecuencia)
                if r.tiempos:
                    hw.pantalla.estado("Tiempos: " + ", ".join(
                        f"{k} {v:.2f}s" for k, v in r.tiempos.items()) + f" | total {r.total:.2f}s")
            elif ev in (Evento.VOL_UP, Evento.VOL_DOWN):
                paso = 0.1 if ev is Evento.VOL_UP else -0.1
                hw.audio_out.volumen = min(1.0, max(0.0, hw.audio_out.volumen + paso))
                hw.pantalla.estado(f"Volumen {hw.audio_out.volumen:.0%}")
            elif ev is Evento.MENU:
                try:
                    if menu(cfg, hw.pantalla):
                        pipeline = crear_pipeline(cfg, hw)
                        hw.pantalla.estado(f"Listo ({cfg.par}, modo {cfg.modo})")
                except ModeloNoConfigurado as e:
                    hw.pantalla.estado(str(e))
    except KeyboardInterrupt:
        return 0
    finally:
        hw.botones.cerrar()


if __name__ == "__main__":
    sys.exit(main())
