from datetime import date, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Locale = Literal["en-IN", "ml-IN", "hi-IN"]
MicrophoneLocale = Literal["auto", "en-IN", "ml-IN", "hi-IN"]
Mode = Literal["live", "sample"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ConversationIn(Strict):
    mode: Mode = "live"
    preferred_locale: Locale = "en-IN"


class Turn(Strict):
    text: str = Field(min_length=1, max_length=2000)
    input_locale: Locale = "en-IN"
    reply_locale: Locale | None = None
    source: Literal["microphone", "keyboard", "dictation", "sample"] = "keyboard"
    client_turn_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{8,80}$")
    revision: int = Field(ge=0)
    proposal_id: str | None = None


class Decision(Strict):
    revision: int = Field(ge=0)
    proposal_id: str = Field(min_length=1, max_length=80)


class LocaleIn(Strict):
    locale: Locale


class SpeechIn(LocaleIn):
    text: str = Field(min_length=1, max_length=2500)


class Observation(Strict):
    text_en: str = Field(min_length=1, max_length=400)
    reported_by: Literal["family", "worker", "household", "unspecified"]


class Extraction(Strict):
    intent: Literal[
        "record_visit",
        "update_draft",
        "list_followups",
        "get_visit_history",
        "create_followup",
        "reschedule_followup",
        "complete_followup",
        "translate_report",
        "read_report",
        "export_report",
        "conversation",
        "weather",
        "help",
    ]
    household: str | None = Field(None, max_length=80)
    area: str | None = Field(None, max_length=80)
    visit_day: date | None = None
    visit_time: time | None = None
    observations: list[Observation] | None = Field(None, max_length=4)
    health_centre_visited: bool | None = None
    requested_follow_up: bool | None = None
    due_day: date | None = None
    due_time: time | None = None
    target_locale: Locale | None = None
    reason_en: str | None = Field(None, max_length=200)
    message: str | None = Field(None, max_length=1200)
    city: str | None = Field(None, max_length=80)

    @field_validator("due_time", "visit_time")
    @classmethod
    def local_clock_only(cls, value):
        if value and (value.tzinfo or value.second or value.microsecond):
            raise ValueError("Use a local hour and minute")
        return value
