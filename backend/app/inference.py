import json
from pathlib import Path

from pydantic import ValidationError

from .calendar import today
from .errors import Problem
from .models import Extraction
from .provider import provider
from .visit_dates import ground_visit

SYSTEM = Path(__file__).with_name("instructions.txt").read_text(encoding="utf-8")
SCHEMA = json.dumps(Extraction.model_json_schema(), ensure_ascii=False)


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
    for _ in range(2):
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
            return ground_visit(fields, text)
        except (ValidationError, KeyError, IndexError, TypeError):
            messages.append(
                {
                    "role": "system",
                    "content": "Return one valid object with only the allowed fields.",
                }
            )
    raise Problem(
        502,
        "INVALID_EXTRACTION",
        "The returned draft could not be validated. Please rephrase.",
    )
