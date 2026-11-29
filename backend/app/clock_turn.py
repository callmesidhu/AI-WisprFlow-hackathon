"""Recognize standalone clock answers; leave compound documentation to extraction."""

import re

from .models import Extraction

NUMBERS = dict(
    zip(
        ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"],
        range(1, 13),
    )
)
NUMBERS.update(
    dict(
        zip(
            ["ഒന്ന്", "രണ്ട്", "മൂന്ന്", "നാല്", "അഞ്ച്", "ആറ്", "ഏഴ്", "എട്ട്", "ഒമ്പത്", "പത്ത്", "പതിനൊന്ന്", "പന്ത്രണ്ട്"], range(1, 13)
        )
    )
)
NUMBERS.update(
    dict(zip(["एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ", "दस", "ग्यारह", "बारह"], range(1, 13)))
)
NUMBERS.update({"ഒൻപത്": 9, "ഒമ്പതു": 9, "പത്തു": 10})
PARTS = {
    "morning": "am",
    "at": "",
    "am": "am",
    "pm": "pm",
    "in the": "",
    "the": "",
    "at night": "pm",
    "evening": "pm",
    "രാവിലെ": "am",
    "വൈകുന്നേരം": "pm",
    "മണിക്ക്": "",
    "മണിക്കു": "",
    "മാറ്റൂ": "",
    "മാറ്റുക": "",
    "വേണ്ട": "/",
    "change it to": "/",
    "change to": "/",
    "instead": "/",
    "सुबह": "am",
    "शाम": "pm",
    "बजे": "",
    "कर दो": "",
    "करें": "",
}


def clock_answer(text, draft):
    if not draft or not (
        draft.get("requested_follow_up")
        or draft.get("kind") in ("reschedule_followup", "create_followup")
    ):
        return None
    normalized = re.sub(r"[,.!?।]", " ", text.lower()).strip()
    for word, number in sorted(NUMBERS.items(), key=lambda x: -len(x[0])):
        normalized = re.sub(r"(?<!\w)" + word + r"(?!\w)", str(number), normalized)
    for word, value in sorted(PARTS.items(), key=lambda x: -len(x[0])):
        normalized = re.sub(r"(?<!\w)" + word + r"(?!\w)", value, normalized)
    normalized = normalized.split("/")[-1].strip()
    match = re.fullmatch(
        r"(?:(am|pm)\s*)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", normalized
    )
    if not match:
        return None
    hour = int(match[2])
    minute = int(match[3] or 0)
    period = match[1] or match[4]
    if period and not 1 <= hour <= 12 or hour > 23 or minute > 59:
        return None
    if not period and 1 <= hour <= 12:
        previous = draft.get("due_time")
        if not previous:
            return None
        period = "am" if int(previous[:2]) < 12 else "pm"
    if period:
        hour = hour % 12 + (12 if period == "pm" else 0)
    return Extraction(intent="update_draft", due_time=f"{hour:02d}:{minute:02d}")
