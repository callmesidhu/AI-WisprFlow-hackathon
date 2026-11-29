from fastapi import APIRouter, Depends, File, Form, Response, UploadFile

from .access import worker
from .errors import Problem
from .models import MicrophoneLocale, SpeechIn
from .voice import MAX_BYTES, synthesize, transcribe

router = APIRouter(prefix="/speech", dependencies=[Depends(worker)])


@router.post("/transcribe")
def recognize(
    file: UploadFile = File(...),  # noqa: B008 - FastAPI form declaration
    locale: MicrophoneLocale = Form("auto"),  # noqa: B008 - FastAPI form declaration
):
    if file.content_type not in {"audio/wav", "audio/x-wav"}:
        raise Problem(415, "UNSUPPORTED_AUDIO", "Use a WAV microphone capture.")
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise Problem(413, "AUDIO_TOO_LARGE", "Please record a shorter turn.")
    return transcribe(data, locale)


@router.post("/synthesize")
def speak(req: SpeechIn):
    return Response(synthesize(req.text, req.locale), media_type="audio/wav")
