import json
import re
from pathlib import Path

from pydantic import ValidationError

from .calendar import today
from .errors import Problem
from .models import Extraction
from .provider import provider
from .visit_dates import ground_followup, ground_visit

SYSTEM = Path(__file__).with_name("instructions.txt").read_text(encoding="utf-8")
SCHEMA = json.dumps(Extraction.model_json_schema(), ensure_ascii=False)
RETURN_REQUEST = re.compile(
    r"\b(?:follow[- ]?up|return|visit again|go back)\b|വീണ്ടും\s+(?:പോക|വര)|तय समय पर फिर|फिर\s+(?:जाना|जाऊँ|मिल)",
    re.IGNORECASE,
)


def extract(text, session, directory):
    context = {
        "turn": text,
        "today_in_Kolkata": today().isoformat(),
        "draft": session.get("draft"),
        "previous_question": session.get("reply"),
        "households": directory,
        "last_report_available": bool(session.get("active_report_id")),
    }
    messages = [
        {"role": "system", "content": SYSTEM + "\nSchema: " + SCHEMA},
        {
            "role": "user",
            "content": "Extract the turn below. Return the intent object. Today refers to today_in_Kolkata. A symptom onset date is not the visit date.\n"
            + json.dumps(context, default=str, ensure_ascii=False),
        },
    ]
    incomplete = None
    for attempt in range(2):
        result = provider.call(
            "/v1/chat/completions",
            json={
                "model": "sarvam-105b",
                "messages": messages,
                "response_format": {
                    "type": "json_schema",
                    "json_schema": {
                        "name": "visit_turn",
                        "schema": Extraction.model_json_schema(),
                        "strict": True,
                    },
                },
                "temperature": 0,
                "max_tokens": 1200,
            },
        )
        try:
            fields = Extraction.model_validate_json(
                result["choices"][0]["message"]["content"]
            )
            fields = ground_followup(ground_visit(fields, text), text)
            if (
                attempt == 0
                and fields.intent == "record_visit"
                and len(text.split()) >= 10
                and (
                    not fields.observations
                    or (
                        RETURN_REQUEST.search(text)
                        and fields.requested_follow_up is not True
                    )
                )
            ):
                incomplete = fields
                messages.append(
                    {
                        "role": "system",
                        "content": "Check the transcript again. Extract every expressly stated family or worker observation and any stated return visit in their separate fields. Leave fields unset if absent. Never put this checklist in reason_en.",
                    }
                )
                continue
            return fields
        except (ValidationError, KeyError, IndexError, TypeError):
            messages.append(
                {
                    "role": "system",
                    "content": "Return one valid object with only the allowed fields.",
                }
            )
    if incomplete is not None:
        return incomplete
    raise Problem(
        502,
        "INVALID_EXTRACTION",
        "The returned draft could not be validated. Please rephrase.",
    )
