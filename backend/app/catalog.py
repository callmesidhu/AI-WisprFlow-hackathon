from .provider import provider
from .sample import SAMPLES


def capabilities():
    state = "configured" if provider.key else "key_not_set"
    return {
        "mode": "synthetic_data_only",
        "live": bool(provider.key),
        "provider": "Sarvam AI",
        "languages": [
            {
                "locale": locale,
                "label": label,
                "script": script,
                "rtl": False,
                "ui": True,
                "stt": state,
                "tts": state,
                "translation": state,
                "status_basis": "configuration",
                "stt_model": "saaras:v4",
                "tts_model": "bulbul:v3",
                "translation_model": "sarvam-translate:v1",
            }
            for locale, label, script in [
                ("en-IN", "English", "Latin"),
                ("ml-IN", "മലയാളം", "Malayalam"),
                ("hi-IN", "हिन्दी", "Devanagari"),
            ]
        ],
        "sample_turns": SAMPLES,
    }
