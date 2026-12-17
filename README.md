**English** | [Español](README.es.md)

# Offline translator to French (with a local LLM)

A voice translator that listens, translates **into French** and says it out loud, **without internet**.
Today it runs on a PC. It is meant to become a pocket device with a
Raspberry Pi 5 (mic + screen + speaker), but that adaptation is **still in development**.

> **Status:** prototype in development. The PC version is implemented (complete
> pipeline with automated tests); the Raspberry Pi 5 version, the on-screen interface and the
> enclosure are later phases.

What sets it apart from other offline translators: it can use a **local LLM** that
remembers the conversation, corrects speech-recognition errors and respects the
*tu / vous* form of address.

The console prompts and some of the docs are in Spanish.

```
Mic ─► speech-to-text ─► translation (fast NMT or LLM) ─► text-to-speech ─► Speaker
                    └────────────► Screen (original + translation)
```

## Who can use it?

Anyone with a PC with Python 3.10 or higher, a microphone and a speaker (the Raspberry Pi 5
is not supported yet). You have to download the models yourself (speech-to-text, translation and, if
you want, an LLM in GGUF format) and set their paths in the configuration. Once
installed it works without internet. **Level: intermediate to advanced.**

## Modes

| Mode | Translation | What it is for |
|---|---|---|
| `rapido` | Neural translation model (CTranslate2 or Argos) | Live conversation |
| `calidad` | Local LLM (llama.cpp, GGUF format) | Important sentences, with context |
| `hibrido` | NMT speaks instantly and the LLM improves the on-screen text | The best of both |

## Models: you choose them

The project **does not include or impose any model**. In `config/config.json` there is a slot
for each one; put in the path of the model you prefer. See [docs/modelos.md](docs/modelos.md) (in Spanish).

## Quick install (PC)

```bash
python -m venv .venv && .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev,nmt,llm]"
cp config/config.example.json config/config.json
cp config/hardware.example.yaml config/hardware.yaml
# edita config/config.json y pon las rutas de tus modelos
python -m traductor
```

In the console: **Enter** starts listening, **Enter** again translates. `m` = menu
(change main language or mode), `+`/`-` = volume, `q` = quit.

## Hardware

- Bill of materials: [hardware/BOM.md](hardware/BOM.md)
- Wiring and pins: [hardware/pinout.md](hardware/pinout.md)
- Assembly diagnostics: `python scripts/check_hardware.py`

## Tools

| Script | What it does |
|---|---|
| `scripts/check_hardware.py` | Lists audio, measures the mic, tests the speaker and the buttons |
| `scripts/bench.py frase.wav` | Latency per stage; checks the target of ≤ 4 s |
| `scripts/gestor_paquetes.py` | Downloads/deletes languages and voices from `manifest.json` with SHA-256 verification |
| `scripts/privacy_check.py` | Pre-commit hook that blocks personal data, tokens, audio files and models |

## Contributing

```bash
python scripts/install_hooks.py   # activa el control de privacidad antes de cada commit
pytest
```

## License

Code under [MIT](LICENSE). Each model you use has its own license: check it before
redistributing it.
