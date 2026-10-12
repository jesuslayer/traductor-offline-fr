# Dónde va cada modelo

El código no trae modelos ni nombres de modelos. Todo se configura en `config/config.json`
(archivo local, no se sube a git). Si falta una ruta, el programa te dice exactamente cuál.

| Clave en `config.json` | Qué poner | Formato |
|---|---|---|
| `modelos.stt.ejecutable` | Ruta al ejecutable de whisper.cpp (`whisper-cli`) | binario |
| `modelos.stt.modelo` | Ruta a un modelo de reconocimiento de voz compatible con whisper.cpp | `.bin` (ggml) |
| `modelos.nmt.motor` | `ctranslate2` o `argos` | texto |
| `modelos.nmt.pares.<origen>-fr` | Carpeta de un modelo de traducción convertido a CTranslate2 (con su tokenizador) para ese par | carpeta |
| `modelos.llm.modelo` | Ruta a un LLM instruct en formato GGUF (solo modos `calidad` e `hibrido`) | `.gguf` |
| `modelos.llm.hilos` / `max_tokens` | Hilos de CPU y tokens máximos de salida | número |
| `modelos.tts.ejecutable` | Ruta al ejecutable de Piper | binario |
| `modelos.tts.voces.fr` | Ruta a una voz francesa de Piper | `.onnx` (+ su `.onnx.json` al lado) |

Con `motor: "argos"` no hace falta la ruta del par: se usan los paquetes que tengas
instalados en Argos Translate.

## Cómo elegir

- **Reconocimiento de voz**: cuanto más grande el modelo, más preciso y más lento.
  En una Pi 5 conviene un modelo pequeño cuantizado; mídelo con `scripts/bench.py`.
- **Traducción NMT**: busca un modelo para tu par de idiomas (ej. español→francés) y
  conviértelo con `ct2-transformers-converter --quantization int8`.
- **LLM**: modelos instruct pequeños (1–4 B parámetros) cuantizados a 4 bits caben en la
  Pi 5 de 8 GB. Elige uno que hable bien tu idioma y francés, y revisa su licencia.
- **Voz**: cualquier voz francesa de Piper.

## Descargas verificadas

Para que el dispositivo pueda "descargar idiomas", copia `config/manifest.example.json`
como `config/manifest.json` y rellena `url` (https) y `sha256` de cada paquete. Luego:

```bash
python scripts/gestor_paquetes.py lista
python scripts/gestor_paquetes.py descargar nmt-es-fr
```

Un archivo cuyo SHA-256 no coincide se descarta y no se instala.
