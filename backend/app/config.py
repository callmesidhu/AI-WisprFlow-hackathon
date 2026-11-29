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


def now():
    return datetime.now(UTC)


def uid():
    return uuid4().hex
