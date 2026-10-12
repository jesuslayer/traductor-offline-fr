"""Traducción con un LLM local (llama.cpp). Ruta del modelo GGUF en config: modelos.llm.modelo.

Aporta lo que un NMT no hace: usa las frases anteriores como contexto, corrige errores
del reconocimiento de voz y respeta el registro tu/vous.
"""

from __future__ import annotations

from typing import Sequence

from ..config import Config

NOMBRES = {"fr": "francés", "es": "español", "en": "inglés", "pt": "portugués",
           "it": "italiano", "de": "alemán"}


def nombre(codigo: str) -> str:
    return NOMBRES.get(codigo, codigo)


def construir_mensajes(texto: str, origen: str, destino: str, registro: str,
                       contexto: Sequence[tuple[str, str]]) -> list[dict]:
    trato = "vouvoiement (vous)" if registro == "vous" else "tutoiement (tu)"
    sistema = (
        f"Eres un intérprete. Traduce del {nombre(origen)} al {nombre(destino)}. "
        f"El texto viene de un reconocimiento de voz y puede tener errores: corrígelos según el sentido. "
        f"Usa {trato}. Responde SOLO con la traducción, sin comillas ni explicaciones."
    )
    mensajes = [{"role": "system", "content": sistema}]
    for orig, trad in contexto:
        mensajes.append({"role": "user", "content": orig})
        mensajes.append({"role": "assistant", "content": trad})
    mensajes.append({"role": "user", "content": texto})
    return mensajes


def limpiar(salida: str) -> str:
    linea = salida.strip().splitlines()[0] if salida.strip() else ""
    return linea.strip().strip('"«»“”').strip()


class LlmLocal:
    def __init__(self, cfg: Config):
        from llama_cpp import Llama

        self.registro = cfg.registro
        self.max_tokens = int(cfg.opcion("llm", "max_tokens", defecto=96))
        self._llm = Llama(model_path=cfg.modelo("llm", "modelo"),
                          n_ctx=2048, n_threads=int(cfg.opcion("llm", "hilos", defecto=4)),
                          verbose=False)

    def traducir(self, texto: str, origen: str, destino: str,
                 contexto: Sequence[tuple[str, str]] = ()) -> str:
        if not texto.strip():
            return ""
        r = self._llm.create_chat_completion(
            messages=construir_mensajes(texto, origen, destino, self.registro, contexto),
            temperature=0.1, max_tokens=self.max_tokens)
        return limpiar(r["choices"][0]["message"]["content"])
