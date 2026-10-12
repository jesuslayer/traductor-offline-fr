#!/usr/bin/env python3
"""Diagnóstico del montaje: lista dispositivos de audio, mide el mic, prueba el parlante
y (en la Pi) muestra qué botón se pulsa.  Uso: python scripts/check_hardware.py"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import sounddevice as sd  # noqa: E402

from traductor.events import BusEventos  # noqa: E402
from traductor.hal.detect import cargar_perfil, crear_hardware, plataforma  # noqa: E402


def main() -> int:
    perfil = cargar_perfil()
    print(f"Plataforma: {plataforma(perfil)}\n\nDispositivos de audio:")
    print(sd.query_devices())

    hw = crear_hardware(perfil)
    print("\n[1/3] Habla 3 segundos para medir el micrófono…")
    hw.audio_in.iniciar()
    time.sleep(3)
    audio = hw.audio_in.detener()
    rms = float(np.sqrt(np.mean(audio ** 2))) if audio.size else 0.0
    print(f"      {audio.size / hw.audio_in.frecuencia:.1f} s grabados, nivel RMS {rms:.4f} "
          + ("OK" if rms > 0.005 else "<- muy bajo: revisa el mic / su nombre en hardware.yaml"))

    print("[2/3] Tono de prueba de 1 s en el parlante…")
    t = np.linspace(0, 1, 22050, endpoint=False)
    hw.audio_out.reproducir((0.3 * np.sin(2 * np.pi * 440 * t)).astype(np.float32), 22050)

    if hw.plataforma == "pi":
        print("[3/3] Pulsa cada botón (PTT, menú, vol+, vol-). Ctrl+C para terminar.")
        bus = BusEventos()
        hw.botones.conectar(bus)
        try:
            while True:
                ev = bus.esperar(0.5)
                if ev:
                    print("      botón:", ev.name)
        except KeyboardInterrupt:
            hw.botones.cerrar()
    else:
        print("[3/3] En PC los botones son el teclado (Enter, m, +, -, q).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
