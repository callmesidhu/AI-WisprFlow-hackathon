import io
import wave
from json import dumps

import httpx
import pytest

from app.clock_turn import clock_answer
from app.errors import Problem
from app.inference import extract
from app.language import preserve_unspecified_child
from app.provider import Gemini, Sarvam
from app.voice import check_audio, transcribe


def test_incomplete_visit_extraction_is_retried(monkeypatch):
    first = {"intent": "record_visit", "household": "Anjali"}
    second = {
        **first,
        "observations": [
            {
                "text_en": "The family said the child felt better.",
                "reported_by": "family",
            }
        ],
        "requested_follow_up": True,
    }
    calls = []

    def respond(path, *, json):
        calls.append(json)
        fields = first if len(calls) == 1 else second
        return {"choices": [{"message": {"content": dumps(fields)}}]}

    monkeypatch.setattr("app.inference.provider.call", respond)
    fields = extract(
        "I visited Anjali today. The family said the child felt better. I will return.",
        {},
        [],
    )
    assert len(calls) == 2
    assert fields.observations[0].reported_by == "family"
    assert fields.requested_follow_up is True
    assert fields.due_time is None


def test_hindi_translation_keeps_reported_child_unspecified():
    translated = "परिवार ने बताया कि बच्ची को कल से बुखार है।"
    assert preserve_unspecified_child(
        "Family reported the child had a fever.", translated
    ) == ("परिवार ने बताया कि बच्चे को कल से बुखार है।")
    assert (
        preserve_unspecified_child("Family reported the child is a girl.", translated)
        == translated
    )


@pytest.mark.parametrize("status,expected", [(401, 502), (429, 429), (503, 502)])
def test_upstream_error(status, expected):
    def respond(req):
        assert req.headers["api-subscription-key"] == "test-only"
        return httpx.Response(status, json={"message": "private upstream message"})

    service = Sarvam("test-only", httpx.MockTransport(respond))
    with pytest.raises(Problem) as e:
        service.call("/translate", json={})
    assert e.value.status == expected and "private" not in e.value.message


def test_valid_wav_and_truncation():
    data = io.BytesIO()
    with wave.open(data, "wb") as w:
        w.setparams((1, 2, 16000, 0, "NONE", "PCM"))
        w.writeframes(b"\0\0" * 3200)
    check_audio(data.getvalue())
    with pytest.raises(Problem):
        check_audio(data.getvalue()[:-20])


@pytest.mark.parametrize(
    "choice,detected,expected",
    [
        ("auto", "ml-IN", "ml-IN"),
        ("auto", "hi-IN", "hi-IN"),
        ("auto", "en-US", "en-IN"),
        ("auto", "ta-IN", None),
        ("auto", None, None),
        ("ml-IN", None, "ml-IN"),
    ],
)
def test_transcription_language(monkeypatch, choice, detected, expected):
    from app.voice import provider

    audio = io.BytesIO()
    with wave.open(audio, "wb") as wav:
        wav.setparams((1, 2, 16000, 0, "NONE", "PCM"))
        wav.writeframes(b"\x10\x00" * 3200)

    def respond(path, *, files, data):
        assert data["language_code"] == ("unknown" if choice == "auto" else choice)
        return {"transcript": "A test phrase.", "language_code": detected}

    monkeypatch.setattr(provider, "call", respond)
    if expected is None:
        with pytest.raises(Problem, match="Try English, Malayalam, or Hindi"):
            transcribe(audio.getvalue(), choice)
    else:
        assert transcribe(audio.getvalue(), choice)["locale"] == expected


@pytest.mark.parametrize(
    "text,clock",
    [
        ("രാവിലെ 9 മണിക്ക്.", "09:00"),
        ("9 വേണ്ട, രാവിലെ 10 മണിക്ക് മാറ്റൂ.", "10:00"),
        ("शाम नौ बजे", "21:00"),
        ("at ten pm", "22:00"),
        ("9", None),
        ("change the household to Meera", None),
    ],
)
def test_clock(text, clock):
    result = clock_answer(text, {"requested_follow_up": True})
    assert (result.due_time.strftime("%H:%M") if result else None) == clock


def test_gemini_extraction_and_error_handling(monkeypatch):
    def fail_respond(req):
        assert req.headers["x-goog-api-key"] == "gemini-test-key"
        return httpx.Response(429, json={"error": {"message": "private quota"}})

    service = Gemini("gemini-test-key", "gemini-3.5-flash-lite", httpx.MockTransport(fail_respond))
    with pytest.raises(Problem) as e:
        service.generate_json("sys", [{"role": "user", "parts": [{"text": "hi"}]}], {})
    assert e.value.status == 429 and "private" not in e.value.message

    calls = []

    def respond(system_prompt, contents, schema, temperature=0, max_tokens=1200):
        calls.append((system_prompt, contents))
        payload = {
            "intent": "record_visit",
            "household": "Lakshmi",
            "observations": [
                {"text_en": "Lakshmi is five months pregnant.", "reported_by": "worker"}
            ],
            "requested_follow_up": True,
            "due_time": "10:00:00.000000-00:00",
        }
        return {"candidates": [{"content": {"parts": [{"text": dumps(payload)}]}}]}

    monkeypatch.setattr("app.inference.gemini_provider.key", "gemini-test-key")
    monkeypatch.setattr("app.inference.gemini_provider.generate_json", respond)
    fields = extract("I visited Lakshmi today. She is 5 months pregnant.", {}, [])
    assert len(calls) == 1
    assert fields.household == "Lakshmi"
    assert fields.requested_follow_up is True
    assert fields.due_time.strftime("%H:%M") == "10:00"
