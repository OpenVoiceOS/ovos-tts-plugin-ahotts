# ovos-tts-plugin-ahotts

An OpenVoiceOS text-to-speech plugin that speaks Basque (`eu`) and Spanish (`es`) through `pyahotts`.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_tts_plugin_ahotts/__init__.py` | `AhoTTSPlugin`, the whole plugin |
| `ovos_tts_plugin_ahotts/version.py` | The version |
| `pyproject.toml` | Metadata, dependencies and the `opm.tts` entry point |
| `test/unittests/` | Unit tests that synthesize real audio |
| `test/end2end/` | The intelligibility test: TTS, then speech recognition, with ovoscope |
| `Dockerfile`, `docker-compose.yml` | The TTS server container |
| `docs/` | The pages, and `check_examples.py`, which compares them with the source |
| `.github/workflows/` | CI |

## Commands

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test/unittests
ruff check .
python3 docs/check_examples.py
```

- `build-tests.yml` builds the package, installs it with the `test` extra and runs `pytest test/unittests`.
- `lint.yml` runs `ruff check` through the shared workflow of `gh-automations`.
- `tts-intelligibility.yml` runs `pytest test/end2end/test_tts_intelligibility.py`. It reports the score and does not fail the build.
- `opm-check.yml` runs the shared plugin check of `gh-automations`.
- The other checks are `license_check.yml`, `pip_audit.yml`, `repo-health.yml` and `release-preview.yml`.

## Rules that the tests and workflows enforce

- A configured language other than `es` or `eu` raises a `ValueError` (`test_rejects_unsupported_config_lang`).
- `get_tts` with another `lang` argument must not raise (`test_unsupported_lang_falls_back_to_basque`).
- `available_languages` is `{"es", "eu"}` (`test_available_languages`).
- `get_tts` returns `(wav_file, None)` and writes a file that is not empty.
- `release_workflow.yml` writes `version.py`. Do not edit it.
- `docker.yml` builds the image on each pull request that changes `Dockerfile`, `.dockerignore`, `pyproject.toml` or `docker.yml`.
- Open pull requests against `dev`.

## Traps

- The `pyahotts` engine synthesizes one sentence in each call. Keep test texts to one sentence.
- A change to the plugin name, the class, the `get_tts` signature, the languages or the container settings needs the same change in `docs/`.
