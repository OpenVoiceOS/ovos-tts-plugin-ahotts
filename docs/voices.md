# Languages and voices

<!-- agent-hint
covers: the languages and voices, the language selection, the audio format and the limits
source: ovos_tts_plugin_ahotts/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: python.md
-->

This page shows which languages the plugin speaks and how it selects one. It also lists the limits that a speaker can meet.

## Languages

`pyahotts` holds one female voice for Basque and one for Spanish.

| Language | Voice |
| :--- | :--- |
| `pt-PT` | not supported |
| `pt-BR` | not supported |
| `es-CO` | `aholab_es_female` |
| `fr-FR` | not supported |
| `it-IT` | not supported |
| `de-DE` | not supported |
| `nl-NL` | not supported |
| `da-DK` | not supported |
| `kab` | not supported |
| `hi-IN` | not supported |
| `bn-IN` | not supported |
| `mwr` | not supported |
| `es` | `aholab_es_female` |
| `eu` | `aholab_eu_female` |

The plugin reads only the part of a language tag before the `-`. So `es-CO` and `es-ES` use the same Spanish voice.

## How the plugin selects the language

At load, the plugin reads `lang` from its configuration block, then `tts.lang`, then the global `lang`. A language other than Basque or Spanish raises a `ValueError`.

For each spoken message, the OpenVoiceOS TTS base class gives the plugin the language of the message session. That language has priority over `lang`. A call with no language uses `lang`.

| Language of the call | Voice |
| :--- | :--- |
| `es`, with or without a region | Spanish |
| `eu`, with or without a region | Basque |
| any other | Basque |

For any other language, the plugin also writes a warning to the log. This occurs even when `lang` is Spanish.

## Audio

The plugin writes a WAV file with one channel, 16 bits and 16 kHz. It returns no phonemes, so OpenVoiceOS gets no mouth movements from it. The plugin has one voice for each language and ignores the `voice` setting.

## Limits

**One sentence in each call.** The engine synthesizes one sentence in each call. The other sentences of the text stay in the engine. A later call in the same language then returns them instead of its own audio. The TTS cache keeps that audio for the later text. The [pyahotts limits](https://github.com/TigreGotico/pyAhoTTS/blob/dev/docs/usage.md#limits) describe this behavior.

With `sentence_tokenize` set to `true`, a spoken message goes to the plugin one sentence at a time. The setting does not apply to three paths: a direct call of `get_tts`, the [server container](docker.md), and a client that asks `ovos-audio` for base64 audio. On these paths, send one sentence in each call.

**Accented letters.** The `pyahotts` synthesis sends UTF-8 text to an engine that reads ISO-8859-15. So the engine reads accented letters and `ñ` incorrectly. [pyAhoTTS issue 25](https://github.com/TigreGotico/pyAhoTTS/issues/25) tracks this.

**Platform.** The `pyahotts` wheel holds the engine for Linux `x86_64` and `aarch64`. The plugin does not load on another system, for example a 32-bit ARM system.

---
[Home](index.md) · [Next →](python.md)
