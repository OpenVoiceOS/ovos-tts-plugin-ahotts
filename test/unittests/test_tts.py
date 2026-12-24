"""Unit tests for the AhoTTS (Basque/Spanish) OVOS TTS plugin.

These exercise the real pyahotts engine bundled with the plugin: they
synthesise audio to disk and assert a non-empty WAV file is produced, plus
cover language handling and the advertised supported languages.
"""
import os
import tempfile
import unittest

from ovos_tts_plugin_ahotts import AhoTTSPlugin


class TestAhoTTSPlugin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tts = AhoTTSPlugin({"lang": "eu"})

    def _synth(self, sentence, lang=None):
        fd, path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        os.remove(path)
        try:
            out, phonemes = self.tts.get_tts(sentence, path, lang=lang)
            self.assertEqual(out, path)
            self.assertIsNone(phonemes)  # ahotts does not return phonemes
            self.assertTrue(os.path.isfile(out), "no wav file was written")
            self.assertGreater(os.path.getsize(out), 0, "wav file is empty")
        finally:
            if os.path.isfile(path):
                os.remove(path)

    def test_basque_synthesis(self):
        self._synth("kaixo mundua", lang="eu")

    def test_spanish_synthesis(self):
        self._synth("hola mundo", lang="es")

    def test_default_lang_synthesis(self):
        # no explicit lang -> falls back to the plugin's configured lang (eu)
        self._synth("kaixo")

    def test_a_region_selects_the_language(self):
        self._synth("hola mundo", lang="es-ES")

    def test_unsupported_language_is_refused(self):
        for lang in ("en", "pt-PT"):
            path = os.path.join(tempfile.mkdtemp(), "out.wav")
            with self.subTest(lang=lang), \
                    self.assertRaisesRegex(ValueError, lang):
                self.tts.get_tts("hello world", path, lang=lang)
            self.assertFalse(os.path.exists(path))

    def test_available_languages(self):
        self.assertEqual(AhoTTSPlugin.available_languages, {"es", "eu"})

    def test_rejects_unsupported_config_lang(self):
        with self.assertRaises(ValueError):
            AhoTTSPlugin({"lang": "en"})


if __name__ == "__main__":
    unittest.main()
