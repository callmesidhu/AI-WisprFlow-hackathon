import io
import wave

import httpx
import pytest

from app.clock_turn import clock_answer
from app.errors import Problem
from app.provider import Sarvam
from app.voice import check_audio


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
