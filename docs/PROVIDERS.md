# Voice and language providers

The server makes HTTPS requests to `api.sarvam.ai` with a backend-only subscription key. The release exposes English, Malayalam and Hindi. Configuration means a key was supplied. Actual calls determine availability.

| Function | Provider contract | Handling |
|---|---|---|
| Transcription | [Saaras REST](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe), `POST /speech-to-text`, `saaras:v4` | Mono PCM16 WAV at 16 kHz. Browser stops at 28 seconds. Server validates length, channel count and codec. |
| Extraction | [Sarvam chat](https://docs.sarvam.ai/api/token-factory/chat-completions), `POST /v1/chat/completions`, `sarvam-105b` | JSON schema, Pydantic validation, one retry for malformed output. The model has no write tools. |
| Translation | [Sarvam Translate](https://docs.sarvam.ai/api-reference/text/translate-text), `POST /translate`, `sarvam-translate:v1` | Translates observation and reason fields. Household identifiers and schedule are rendered separately. |
| Speech output | [Bulbul REST](https://docs.sarvam.ai/api-reference/text-to-speech/convert), `POST /text-to-speech`, `bulbul:v3`, `shubh` | Validated WAV response. Playback starts on request or when the worker enables spoken replies. |
| External dictation | [Wispr Flow](https://docs.wisprflow.ai/articles/1621472516-flow-fails-to-detect-text-fields-or-inserts-incorrectly-on-non-qwerty-keyboard-layouts) | Focus the Quick report field and use Flow's configured dictation control. Paste is also supported. |

The local sample uses six fixed prompts per language and a small translation dictionary for the fictional visit. Its review and save stages use the same repository and approval gate. Live failures return an error and preserve the previous draft. Sample and live provenance are visible on the report.

A key-free clone has no cloud dependency at runtime for the sample. Initial image, package and SDK downloads require internet. Continuous microphone listening, background alarms and offline inference are outside this prototype.
