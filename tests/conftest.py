import json
import shutil
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture
def cfg_tmp(tmp_path):
    """Config a partir del ejemplo, guardada en una carpeta temporal."""
    from traductor.config import Config

    ejemplo = tmp_path / "config.example.json"
    shutil.copy(RAIZ / "config" / "config.example.json", ejemplo)
    return Config.cargar(tmp_path / "config.json", ejemplo)


@pytest.fixture
def escribir_json(tmp_path):
    def _escribir(nombre, datos):
        ruta = tmp_path / nombre
        ruta.write_text(json.dumps(datos), encoding="utf-8")
        return ruta
    return _escribir
