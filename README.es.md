[English](README.md) | **Español**

# Traductor offline a francés (con LLM local)

Traductor de voz que escucha, traduce **al francés** y lo dice en voz alta, **sin internet**.
Hoy se usa en un PC. Está pensado para convertirse en un dispositivo de bolsillo con una
Raspberry Pi 5 (mic + pantalla + parlante), pero esa adaptación **todavía está en desarrollo**.

> **Estado:** prototipo en desarrollo. La versión para PC está implementada (pipeline
> completo con pruebas automáticas); la versión para Raspberry Pi 5, la interfaz en
> pantalla y la carcasa son fases siguientes.

Lo que lo diferencia de otros traductores offline: puede usar un **LLM local** que
recuerda la conversación, corrige errores del reconocimiento de voz y respeta el trato
*tu / vous*.

```
Mic ─► voz a texto ─► traducción (NMT rápido o LLM) ─► texto a voz ─► Parlante
                 └────────────► Pantalla (original + traducción)
```

## ¿Quién puede usarlo?

Cualquiera con un PC con Python 3.10 o superior, micrófono y parlante (la Raspberry Pi 5
todavía no está soportada). Tienes que descargar tú los modelos (voz a texto, traducción y, si
quieres, un LLM en formato GGUF) e indicar sus rutas en la configuración. Una vez
instalado funciona sin internet. **Nivel: intermedio a avanzado.**

## Modos

| Modo | Traducción | Para qué |
|---|---|---|
| `rapido` | Modelo de traducción neuronal (CTranslate2 o Argos) | Conversación en vivo |
| `calidad` | LLM local (llama.cpp, formato GGUF) | Frases importantes, con contexto |
| `hibrido` | NMT habla al instante y el LLM mejora el texto en pantalla | Lo mejor de ambos |

## Modelos: los eliges tú

El proyecto **no incluye ni impone ningún modelo**. En `config/config.json` hay un hueco
para cada uno; pon la ruta del modelo que prefieras. Ver [docs/modelos.md](docs/modelos.md).

## Instalación rápida (PC)

```bash
python -m venv .venv && .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev,nmt,llm]"
cp config/config.example.json config/config.json
cp config/hardware.example.yaml config/hardware.yaml
# edita config/config.json y pon las rutas de tus modelos
python -m traductor
```

En la consola: **Enter** empieza a escuchar, **Enter** otra vez traduce. `m` = menú
(cambiar idioma principal o modo), `+`/`-` = volumen, `q` = salir.

## Hardware

- Lista de materiales: [hardware/BOM.md](hardware/BOM.md)
- Cableado y pines: [hardware/pinout.md](hardware/pinout.md)
- Diagnóstico del montaje: `python scripts/check_hardware.py`

## Herramientas

| Script | Qué hace |
|---|---|
| `scripts/check_hardware.py` | Lista audio, mide el mic, prueba el parlante y los botones |
| `scripts/bench.py frase.wav` | Latencia por etapa; comprueba el objetivo de ≤ 4 s |
| `scripts/gestor_paquetes.py` | Descarga/borra idiomas y voces del `manifest.json` con verificación SHA-256 |
| `scripts/privacy_check.py` | Hook pre-commit que bloquea datos personales, tokens, audios y modelos |

## Contribuir

```bash
python scripts/install_hooks.py   # activa el control de privacidad antes de cada commit
pytest
```

## Licencia

Código bajo [MIT](LICENSE). Cada modelo que uses tiene su propia licencia: revísala antes
de redistribuirlo.
