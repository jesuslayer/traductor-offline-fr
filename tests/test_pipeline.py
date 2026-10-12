import numpy as np

from traductor.hal.base import AudioOut, Pantalla
from traductor.pipeline import Pipeline
from traductor.translate.llm import construir_mensajes, limpiar


class SttFalso:
    def __init__(self, texto):
        self.texto = texto

    def transcribir(self, audio, frecuencia, idioma):
        return self.texto


class TradFalso:
    def __init__(self, prefijo):
        self.prefijo, self.contextos = prefijo, []

    def traducir(self, texto, origen, destino, contexto=()):
        self.contextos.append(list(contexto))
        return f"{self.prefijo}:{texto}"


class TtsFalso:
    def sintetizar(self, texto):
        return np.zeros(100, dtype=np.float32), 22050


class PantallaMem(Pantalla):
    def __init__(self):
        self.mostrado, self.estados = [], []

    def estado(self, texto):
        self.estados.append(texto)

    def mostrar(self, original, traduccion, nota=""):
        self.mostrado.append((original, traduccion, nota))


class ParlanteMem(AudioOut):
    def __init__(self):
        self.reproducido = 0

    def reproducir(self, audio, frecuencia):
        self.reproducido += 1


def crear(texto="hola", refinador=None):
    p, s = PantallaMem(), ParlanteMem()
    trad = TradFalso("nmt")
    pipe = Pipeline(SttFalso(texto), trad, TtsFalso(), p, s, "es", "fr", refinador, 2)
    return pipe, trad, p, s


AUDIO = np.zeros(16000, dtype=np.float32)


def test_flujo_completo_mide_tiempos():
    pipe, _, p, s = crear()
    r = pipe.procesar(AUDIO, 16000)
    assert r.traduccion == "nmt:hola"
    assert set(r.tiempos) == {"stt", "traduccion", "tts"}
    assert s.reproducido == 1 and p.mostrado[0][:2] == ("hola", "nmt:hola")


def test_sin_texto_no_traduce():
    pipe, trad, _, s = crear(texto="")
    r = pipe.procesar(AUDIO, 16000)
    assert r.traduccion == "" and trad.contextos == [] and s.reproducido == 0


def test_contexto_limitado():
    pipe, trad, _, _ = crear()
    for _ in range(4):
        pipe.procesar(AUDIO, 16000)
    assert len(trad.contextos[-1]) == 2


def test_hibrido_refina_y_actualiza_historial():
    llm = TradFalso("llm")
    pipe, _, p, _ = crear(refinador=llm)
    pipe.procesar(AUDIO, 16000)
    pipe.esperar_refinado(2)
    assert p.mostrado[-1] == ("hola", "llm:hola", "versión mejorada por el LLM")
    assert pipe.historial[-1] == ("hola", "llm:hola")


def test_fallo_del_refinador_no_rompe():
    class Roto:
        def traducir(self, *a, **k):
            raise RuntimeError("sin memoria")

    pipe, _, p, s = crear(refinador=Roto())
    r = pipe.procesar(AUDIO, 16000)
    pipe.esperar_refinado(2)
    assert r.traduccion == "nmt:hola" and s.reproducido == 1
    assert any("Refinado no disponible" in e for e in p.estados)


def test_prompt_llm_usa_registro_y_contexto():
    m = construir_mensajes("¿y tú?", "es", "fr", "tu", [("hola", "salut")])
    assert "tutoiement" in m[0]["content"] and "español" in m[0]["content"]
    assert [x["role"] for x in m] == ["system", "user", "assistant", "user"]


def test_limpiar_salida_llm():
    assert limpiar('« Bonjour »\nNota: ...') == "Bonjour"
    assert limpiar("") == ""
