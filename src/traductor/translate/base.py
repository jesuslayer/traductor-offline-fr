"""Interfaz común de traducción y selección del motor según el modo."""

from __future__ import annotations

from typing import Protocol, Sequence

from ..config import Config


class Traductor(Protocol):
    def traducir(self, texto: str, origen: str, destino: str,
                 contexto: Sequence[tuple[str, str]] = ()) -> str:
        """`contexto` = frases previas (original, traducción), de la más antigua a la más reciente."""
        ...


def crear_nmt(cfg: Config) -> Traductor:
    motor = cfg.opcion("nmt", "motor", defecto="ctranslate2")
    if motor == "argos":
        from .nmt import ArgosNmt
        return ArgosNmt()
    if motor == "ctranslate2":
        from .nmt import CTranslate2Nmt
        return CTranslate2Nmt(cfg.modelo("nmt", "pares", cfg.par))
    raise ValueError(f"motor nmt desconocido: {motor!r} (usa 'ctranslate2' o 'argos')")


def crear_llm(cfg: Config) -> Traductor:
    from .llm import LlmLocal
    return LlmLocal(cfg)


def crear_traductores(cfg: Config) -> tuple[Traductor, Traductor | None]:
    """Devuelve (traductor_principal, refinador_opcional) según cfg.modo.

    rapido  -> (NMT, None)
    calidad -> (LLM, None)
    hibrido -> (NMT, LLM)   el NMT habla al instante y el LLM mejora el texto en pantalla
    """
    if cfg.modo == "rapido":
        return crear_nmt(cfg), None
    if cfg.modo == "calidad":
        return crear_llm(cfg), None
    return crear_nmt(cfg), crear_llm(cfg)
