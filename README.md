# OVOS TTS Plugin AhoTTS

<!-- agent-hint
covers: what the plugin does, how to install it and how to configure it
source: ovos_tts_plugin_ahotts/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) text-to-speech plugin speaks Basque (`eu`) and Spanish (`es`). It uses [AhoTTS](https://github.com/aholab/AhoTTS) through the [pyahotts](https://github.com/TigreGotico/pyAhoTTS) binding. The synthesis runs on your machine and needs no model download and no cloud service.

## Install

```bash
uv pip install --prerelease=allow ovos-tts-plugin-ahotts
```

The flag lets `uv` select a prerelease. It is necessary because the stable version 0.1.1 requires an `ovos-plugin-manager` older than 2.0.0.

Install the plugin in the Python environment that runs OpenVoiceOS. The engine inside `pyahotts` runs on Linux `x86_64` and `aarch64`.

## Configuration

Add this to `mycroft.conf`:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-ahotts",
    "ovos-tts-plugin-ahotts": {
      "sentence_tokenize": true
    }
  }
}
```

| Key in `tts.ovos-tts-plugin-ahotts` | Default | Effect |
| :--- | :--- | :--- |
| `lang` | `tts.lang`, then the global `lang` | The language at load. It must be Basque (`eu`) or Spanish (`es`), with or without a region. Another value stops the load with a `ValueError`. |
| `sentence_tokenize` | `false` | With `true`, the OpenVoiceOS TTS base class splits a spoken message into sentences and gives the plugin one sentence in each call. |

If your assistant uses another language, add `"lang": "eu"` or `"lang": "es"` to the plugin block. The language of a spoken message has priority over this key. See [how the plugin selects the language](docs/voices.md#how-the-plugin-selects-the-language).

## Example

```python
from ovos_tts_plugin_ahotts import AhoTTSPlugin

tts = AhoTTSPlugin({"lang": "eu"})
tts.get_tts("Kaixo mundua", "kaixo.wav")
tts.get_tts("Hola mundo", "hola.wav", lang="es")
```

Each call writes a WAV file.

## Limits

- Keep `sentence_tokenize` set to `true`. The engine synthesizes one sentence in each call. The other sentences of the text come out of later calls ([pyAhoTTS issue 27](https://github.com/TigreGotico/pyAhoTTS/issues/27)).
- The engine reads accented letters and `ñ` incorrectly ([pyAhoTTS issue 25](https://github.com/TigreGotico/pyAhoTTS/issues/25)).

See [all limits](docs/voices.md#limits).

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Languages and voices](docs/voices.md) | The languages, the language selection, the audio format and the limits |
| [Use from Python](docs/python.md) | The `AhoTTSPlugin` class, its method and its errors |
| [Server container](docs/docker.md) | The plugin as an HTTP server in Docker |
| [OVOS technical manual: TTS plugins](https://openvoiceos.github.io/beta-technical-manual/tts-plugins-reference/) | The entry for this plugin among the other TTS plugins |

## Credits

[TigreGotico](https://tigregotico.pt) developed this plugin for OpenVoiceOS under the [ILENIA](https://proyectoilenia.es) project.

<img src="img.png" width="128" alt="Logo of the ILENIA project"/>

> This plugin was funded by the Ministerio para la Transformación Digital y de la Función Pública and Plan de Recuperación, Transformación y Resiliencia - Funded by EU – NextGenerationEU within the framework of the project [ILENIA](https://proyectoilenia.es) with reference 2022/TL22/00215337

## License

The plugin has the [Apache-2.0 license](LICENSE). The engine and the voices come with `pyahotts` under other terms, GPL-3.0+ for the engine and CC BY-SA 3.0 for the voices. See the [pyAhoTTS licensing page](https://github.com/TigreGotico/pyAhoTTS/blob/dev/docs/licensing.md).
