import hashlib

import pytest

from traductor import packs


def paquete(tmp_path, contenido=b"modelo de prueba", sha=None):
    origen = tmp_path / "origen.bin"
    origen.write_bytes(contenido)
    return {"id": "x", "url": origen.as_uri(), "destino": "modelos/x.bin",
            "sha256": sha or hashlib.sha256(contenido).hexdigest()}


def test_descarga_verificada(tmp_path):
    raiz = tmp_path / "proyecto"
    raiz.mkdir()
    p = paquete(tmp_path)
    destino = packs.descargar(p, raiz)
    assert destino.read_bytes() == b"modelo de prueba"
    assert packs.instalado(p, raiz)
    packs.borrar(p, raiz)
    assert not packs.instalado(p, raiz)


def test_sha_incorrecto_no_instala(tmp_path):
    raiz = tmp_path / "proyecto"
    raiz.mkdir()
    p = paquete(tmp_path, sha="0" * 64)
    with pytest.raises(packs.ErrorPaquete):
        packs.descargar(p, raiz)
    assert not packs.instalado(p, raiz)
    assert not list((raiz / "modelos").glob("*.parcial"))


def test_requiere_url_y_sha(tmp_path):
    with pytest.raises(packs.ErrorPaquete):
        packs.descargar({"id": "x", "url": "", "sha256": "", "destino": "modelos/x"}, tmp_path)


def test_rechaza_http(tmp_path):
    with pytest.raises(packs.ErrorPaquete):
        packs.descargar({"id": "x", "url": "http://a/b", "sha256": "a", "destino": "m/x"}, tmp_path)


def test_rechaza_destino_fuera(tmp_path):
    with pytest.raises(packs.ErrorPaquete):
        packs.ruta_destino({"destino": "../fuera.bin"}, tmp_path)


def test_manifest_inexistente(tmp_path):
    assert packs.cargar_manifest(tmp_path / "no.json") == []
