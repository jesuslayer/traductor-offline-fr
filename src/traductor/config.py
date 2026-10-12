"""Carga y guarda la configuración del usuario.

`config/config.json` es local (está en .gitignore). Si no existe se crea a partir de
`config/config.example.json`. Los modelos NO vienen definidos: cada ruta está vacía
y el usuario pone la del modelo que elija.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CONFIG_DIR = RAIZ / "config"
RUTA_CONFIG = CONFIG_DIR / "config.json"
RUTA_EJEMPLO = CONFIG_DIR / "config.example.json"

MODOS = ("rapido", "calidad", "hibrido")
REGISTROS = ("tu", "vous")


class ModeloNoConfigurado(RuntimeError):
    """Falta la ruta de un modelo en la configuración."""

    def __init__(self, clave: str):
        super().__init__(
            f"Falta el modelo '{clave}'. Edita config/config.json y pon la ruta del "
            f"modelo que quieras usar en \"{clave}\" (ver docs/modelos.md)."
        )
        self.clave = clave


class Config:
    def __init__(self, datos: dict, ruta: Path = RUTA_CONFIG):
        self.datos = datos
        self.ruta = ruta
        self.validar()

    # --- carga / guardado -------------------------------------------------
    @classmethod
    def cargar(cls, ruta: Path = RUTA_CONFIG, ejemplo: Path = RUTA_EJEMPLO) -> "Config":
        fuente = ruta if ruta.exists() else ejemplo
        datos = json.loads(fuente.read_text(encoding="utf-8"))
        cfg = cls(datos, ruta)
        if not ruta.exists():
            cfg.guardar()
        return cfg

    def guardar(self) -> None:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        self.ruta.write_text(json.dumps(self.datos, indent=2, ensure_ascii=False), encoding="utf-8")

    def validar(self) -> None:
        if self.modo not in MODOS:
            raise ValueError(f"modo debe ser uno de {MODOS}, no {self.modo!r}")
        if self.registro not in REGISTROS:
            raise ValueError(f"registro debe ser uno de {REGISTROS}, no {self.registro!r}")

    # --- idiomas ----------------------------------------------------------
    @property
    def idioma_origen(self) -> str | None:
        return self.datos.get("idioma_origen")

    @idioma_origen.setter
    def idioma_origen(self, codigo: str) -> None:
        codigo = codigo.strip().lower()
        if not codigo.isalpha() or not 2 <= len(codigo) <= 3:
            raise ValueError(f"código de idioma inválido: {codigo!r} (usa ISO 639, ej. 'es')")
        self.datos["idioma_origen"] = codigo

    @property
    def idioma_destino(self) -> str:
        return self.datos.get("idioma_destino", "fr")

    @property
    def par(self) -> str:
        return f"{self.idioma_origen}-{self.idioma_destino}"

    @property
    def modo(self) -> str:
        return self.datos.get("modo", "rapido")

    @modo.setter
    def modo(self, valor: str) -> None:
        anterior = self.datos.get("modo")
        self.datos["modo"] = valor
        try:
            self.validar()
        except ValueError:
            self.datos["modo"] = anterior
            raise

    @property
    def registro(self) -> str:
        return self.datos.get("registro", "vous")

    @property
    def contexto_frases(self) -> int:
        return int(self.datos.get("contexto_frases", 4))

    # --- modelos (solo rutas; nunca nombres por defecto) -------------------
    def modelo(self, *claves: str) -> str:
        """Devuelve la ruta configurada en modelos.<claves...> o lanza ModeloNoConfigurado."""
        nodo = self.datos.get("modelos", {})
        for c in claves:
            nodo = nodo.get(c, {}) if isinstance(nodo, dict) else {}
        if not isinstance(nodo, str) or not nodo.strip():
            raise ModeloNoConfigurado("modelos." + ".".join(claves))
        return str(Path(nodo).expanduser())

    def opcion(self, *claves: str, defecto=None):
        nodo = self.datos.get("modelos", {})
        for c in claves:
            if not isinstance(nodo, dict) or c not in nodo:
                return defecto
            nodo = nodo[c]
        return nodo

    def copia(self) -> dict:
        return copy.deepcopy(self.datos)
