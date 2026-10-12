"""Traducción neuronal clásica (rápida). El modelo es una carpeta convertida a CTranslate2."""

from __future__ import annotations

from typing import Sequence


class CTranslate2Nmt:
    """Carpeta de modelo CTranslate2 que incluya también los archivos del tokenizador."""

    def __init__(self, carpeta_modelo: str, hilos: int = 4):
        import ctranslate2
        from transformers import AutoTokenizer

        self._tok = AutoTokenizer.from_pretrained(carpeta_modelo, local_files_only=True)
        self._tr = ctranslate2.Translator(carpeta_modelo, device="cpu",
                                          compute_type="int8", intra_threads=hilos)

    def traducir(self, texto: str, origen: str, destino: str,
                 contexto: Sequence[tuple[str, str]] = ()) -> str:
        if not texto.strip():
            return ""
        tokens = self._tok.convert_ids_to_tokens(self._tok.encode(texto))
        res = self._tr.translate_batch([tokens], beam_size=2, max_decoding_length=256)
        ids = self._tok.convert_tokens_to_ids(res[0].hypotheses[0])
        return self._tok.decode(ids, skip_special_tokens=True)


class ArgosNmt:
    """Usa los paquetes que el usuario haya instalado en Argos Translate."""

    def __init__(self):
        import argostranslate.translate  # noqa: F401

    def traducir(self, texto: str, origen: str, destino: str,
                 contexto: Sequence[tuple[str, str]] = ()) -> str:
        import argostranslate.translate as at

        return at.translate(texto, origen, destino) if texto.strip() else ""
