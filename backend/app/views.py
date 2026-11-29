from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from .models import Locale, Mode


class ReplyTurn(BaseModel):
    role: Literal["worker", "assistant"]
    text: str


class Proposal(BaseModel):
    id: str
    kind: str
    revision: int
    expires_at: datetime


class SavedAction(BaseModel):
    record_id: str
    followup_id: str | None
    kind: str


class ReviewField(BaseModel):
    key: Literal["household", "visit", "observations", "action", "followup"]
    value: str
    changed: bool
    previous: str | None = None


class ConversationView(BaseModel):
    id: str = Field(alias="_id")
    mode: Mode
    preferred_locale: Locale
    reply_locale: Locale
    source_locale: Locale
    state: Literal[
        "ready",
        "needs_clarification",
        "awaiting_confirmation",
        "committing",
        "saved",
        "canceled",
    ]
    revision: int
    draft: dict | None
    pending_action: Proposal | None
    result: SavedAction | None
    turns: list[ReplyTurn]
    reply: str
    review_fields: list[ReviewField] = Field(default_factory=list)
    review_prompt: str | None = None
    active_report_id: str | None = None
    expires_at: datetime


class TranslationView(BaseModel):
    locale: Locale
    text: str
    revision: int
    mode: Mode
