# Server container

<!-- agent-hint
covers: how to run and build the container that serves the plugin over HTTP
source: Dockerfile, docker-compose.yml, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: voices.md
-->

The repository has a container that serves this plugin with [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server). Any HTTP client can then get Basque and Spanish speech from it.

## Run the container

```bash
docker run --rm -p 9666:9666 ghcr.io/openvoiceos/ovos-tts-plugin-ahotts:dev
```

Then ask for audio:

```bash
curl "http://localhost:9666/v2/synthesize?utterance=Kaixo%20mundua" -o kaixo.wav
curl "http://localhost:9666/v2/synthesize?utterance=Hola%20mundo&lang=es" -o hola.wav
```

The synthesis is local: the container needs no model download and no cloud API key. The server gives the plugin the whole text in one call, so send one sentence in each request. See [the limits](voices.md#limits).

## Routes

| Route | What it returns |
| :--- | :--- |
| `GET /status` | The plugin name, the languages and the default language |
| `GET /v2/synthesize?utterance=...` | The audio file. Other query parameters, such as `lang`, go to the plugin. |

`ovos-tts-server` also has routes that are compatible with other TTS services, for example ElevenLabs under `/elevenlabs`.

## Image tags

The `docker.yml` workflow publishes `ghcr.io/openvoiceos/ovos-tts-plugin-ahotts`. It builds the image on a GitHub `ubuntu-latest` runner with no platform list, so the image is for `x86_64`. On `aarch64`, build the image on your machine.

| Tag | Source of the build |
| :--- | :--- |
| `dev` | a push to `dev` |
| `latest` | a push to `master` |

The workflow also adds a `sha-<commit>` tag to each image that it publishes.

## Build the image

The image serves Basque by default. The `AHOTTS_LANG` build argument, `eu` or `es`, sets another default language.

```bash
docker build --build-arg AHOTTS_LANG=es -t ahotts-es .
docker run --rm -p 9666:9666 ahotts-es
```

## Compose

The `docker-compose.yml` file runs the server on port `9666` and checks `/status`. Its `image` line names the `latest` tag. To run the `dev` image, change the tag on that line to `dev`. Then start it:

```bash
docker compose up
```

---
[← Prev](python.md) · [Home](index.md)
