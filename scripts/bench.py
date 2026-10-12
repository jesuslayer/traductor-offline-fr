#!/usr/bin/env python3
"""Mide la latencia por etapa con un WAV de prueba (sin mic ni parlante).

Uso: python scripts/bench.py frase.wav [--modo rapido|calidad|hibrido] [--veces 3]
Usa los modelos de config/config.json.
"""

from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from traductor.config import Config  # noqa: E402
from traductor.hal.base import AudioOut, Pantalla  # noqa: E402
from traductor.main import crear_pipeline  # noqa: E402
from traductor.tts import leer_wav  # noqa: E402


class Silencio(AudioOut):
    def reproducir(self, audio, frecuencia):
        pass


class Muda(Pantalla):
    def estado(self, texto):
        pass

    def mostrar(self, original, traduccion, nota=""):
        print(f"  {original!r} -> {traduccion!r}" + (f" ({nota})" if nota else ""))


class HwFalso:
    pantalla, audio_out = Muda(), Silencio()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--modo")
    ap.add_argument("--veces", type=int, default=3)
    a = ap.parse_args()

    cfg = Config.cargar()
    if a.modo:
        cfg.modo = a.modo
    if not cfg.idioma_origen:
        sys.exit("Define idioma_origen en config/config.json")
    audio, f = leer_wav(Path(a.wav))
    pipe = crear_pipeline(cfg, HwFalso())

    tiempos: dict[str, list[float]] = {}
    for _ in range(a.veces):
        r = pipe.procesar(audio, f)
        pipe.esperar_refinado()
        for k, v in r.tiempos.items():
            tiempos.setdefault(k, []).append(v)
        tiempos.setdefault("total", []).append(r.total)

    print(f"\nModo {cfg.modo}, {a.veces} repeticiones (mediana):")
    for k, v in tiempos.items():
        print(f"  {k:<11} {statistics.median(v):6.2f} s")
    ok = statistics.median(tiempos["total"]) <= 4.0
    print("Objetivo <= 4 s:", "CUMPLE" if ok else "NO CUMPLE")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
