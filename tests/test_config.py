import json

import pytest

from traductor.config import RUTA_EJEMPLO, Config, ModeloNoConfigurado


def test_ejemplo_no_trae_modelos():
    """El ejemplo solo marca dónde va cada modelo: todas las rutas vacías."""
    datos = json.loads(RUTA_EJEMPLO.read_text(encoding="utf-8"))

    def rutas(nodo):
        if isinstance(nodo, dict):
            for v in nodo.values():
                yield from rutas(v)
        elif isinstance(nodo, str):
            yield nodo

    m = datos["modelos"]
    valores = list(rutas({k: v for k, v in m.items()}))
    assert all(v in ("", "ctranslate2") for v in valores)


def test_primer_arranque_crea_config(cfg_tmp):
    assert cfg_tmp.ruta.exists()
    assert cfg_tmp.idioma_origen is None
    assert cfg_tmp.idioma_destino == "fr"


def test_idioma_origen_modificable(cfg_tmp):
    cfg_tmp.idioma_origen = " ES "
    cfg_tmp.guardar()
    assert Config.cargar(cfg_tmp.ruta).idioma_origen == "es"
    cfg_tmp.idioma_origen = "pt"
    assert cfg_tmp.par == "pt-fr"


@pytest.mark.parametrize("malo", ["", "español", "e1", "../x"])
def test_idioma_invalido(cfg_tmp, malo):
    with pytest.raises(ValueError):
        cfg_tmp.idioma_origen = malo


def test_modo_invalido_no_cambia(cfg_tmp):
    with pytest.raises(ValueError):
        cfg_tmp.modo = "turbo"
    assert cfg_tmp.modo == "rapido"


def test_modelo_vacio_explica_donde_ponerlo(cfg_tmp):
    with pytest.raises(ModeloNoConfigurado) as e:
        cfg_tmp.modelo("llm", "modelo")
    assert "modelos.llm.modelo" in str(e.value)


def test_modelo_configurado(cfg_tmp):
    cfg_tmp.datos["modelos"]["llm"]["modelo"] = "modelos/mi_llm.gguf"
    assert cfg_tmp.modelo("llm", "modelo").endswith("mi_llm.gguf")
