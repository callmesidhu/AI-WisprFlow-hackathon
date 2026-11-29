import base64
import binascii
import io
import wave
from typing import get_args

from .errors import Problem
from .models import Locale
from .provider import provider

MAX_BYTES = 960_100


def check_audio(data):
    try:
        with wave.open(io.BytesIO(data)) as audio:
            frames = audio.getnframes()
            if (audio.getsampwidth(), audio.getnchannels(), audio.getframerate()) != (
                2,
                1,
                16000,
            ):
                raise ValueError()
            samples = audio.readframes(frames)
            if not 1600 <= frames <= 480000 or len(samples) != frames * 2:
                raise ValueError()
            return samples
    except (EOFError, ValueError, wave.Error):
        raise Problem(
            415, "UNSUPPORTED_AUDIO", "Use 0.1–30 seconds of mono 16 kHz PCM WAV."
        )


def transcribe(data, locale):
    if not any(check_audio(data)):
        raise Problem(
            422,
            "SILENT_AUDIO",
            "No microphone signal. Check the microphone and try again.",
        )
    result = provider.call(
        "/speech-to-text",
        files={"file": ("turn.wav", data, "audio/wav")},
        data={
            "model": "saaras:v4",
            "language_code": "unknown" if locale == "auto" else locale,
            "mode": "transcribe",
        },
    )
    text = (result.get("transcript") or "").strip()
    if not text or len(text) > 2000:
        raise Problem(
            422,
            "REVIEW_AUDIO",
            "No usable turn. Try a shorter recording or type your note.",
        )
    detected = result.get("language_code") if locale == "auto" else locale
    if isinstance(detected, str) and (detected == "en" or detected.startswith("en-")):
        detected = "en-IN"
    if detected not in get_args(Locale):
        raise Problem(
            422,
            "LANGUAGE_UNAVAILABLE",
            "Try English, Malayalam, or Hindi, or select your microphone language in Settings.",
        )
    return {"text": text, "locale": detected}


def synthesize(text, locale):
    result = provider.call(
        "/text-to-speech",
        json={
            "text": text,
            "language_code": locale,
            "model": "bulbul:v3",
            "speaker": "shubh",
            "output_audio_codec": "wav",
        },
    )
    try:
        data = base64.b64decode(result["audios"][0], validate=True)
        if not data.startswith(b"RIFF") or data[8:12] != b"WAVE":
            raise ValueError()
        return data
    except (KeyError, IndexError, TypeError, ValueError, binascii.Error):
        raise Problem(
            502, "INVALID_AUDIO", "Speech playback is unavailable for this reply."
        )
