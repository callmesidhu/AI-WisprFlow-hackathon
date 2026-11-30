import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
SESSION_TTL = timedelta(days=2)
PROPOSAL_TTL = timedelta(minutes=15)
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DATABASE = os.getenv("MONGO_DB", "ashasathi")
API_KEY = os.getenv("SARVAM_API_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = (
    os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    or "gemini-3.5-flash-lite"
)
PROVIDER_CALL_LIMIT = max(0, int(os.getenv("ASHA_PROVIDER_CALL_LIMIT", "0") or "0"))


def now():
    return datetime.now(UTC)


def uid():
    return uuid4().hex
