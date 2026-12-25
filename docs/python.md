# Use from Python

<!-- agent-hint
covers: the AhoTTSPlugin class, the get_tts method and the errors
source: ovos_tts_plugin_ahotts/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: voices.md
-->

This page shows how to call the plugin without a running assistant. Use it to make audio files or to test the voices.

## Example

```python
from ovos_tts_plugin_ahotts import AhoTTSPlugin

tts = AhoTTSPlugin({"lang": "es"})
wav_file, phonemes = tts.get_tts("Hola mundo", "hola.wav")
tts.get_tts("Kaixo mundua", "kaixo.wav", lang="eu")
```

`wav_file` is the path that you gave, and `phonemes` is `None`.

## `AhoTTSPlugin(config=None)`

The class is a subclass of the `TTS` class of [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager). `config` is the plugin block of `mycroft.conf` as a dictionary. The constructor creates one `pyahotts` engine, which the object uses for all calls.

The constructor raises a `ValueError` when the language is not Basque or Spanish. Give `lang` in `config`, as in the example, so that the result does not depend on the configuration of the machine.

`AhoTTSPlugin.available_languages` is `{"es", "eu"}`.

## `get_tts(sentence, wav_file, lang=None, voice=None)`

| Argument | Effect |
| :--- | :--- |
| `sentence` | The text to speak. Give one sentence in each call. |
| `wav_file` | The path of the WAV file to write. |
| `lang` | The language of this call. The default is the language of the object. |
| `voice` | The plugin ignores it. |

The method returns `(wav_file, None)`. It returns the path also when the engine gives no audio. In that case it writes no file, so make sure that the file exists.

A `lang` other than Basque or Spanish does not raise an error. The plugin writes a warning and uses the Basque voice.

See [the limits](voices.md#limits) before you give the plugin a long or accented text.

---
[← Prev](voices.md) · [Home](index.md) · [Next →](docker.md)
