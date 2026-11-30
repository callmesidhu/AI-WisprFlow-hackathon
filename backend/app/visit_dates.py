"""Ground relative visit dates in the visit clause, independently of symptom onset."""

import re
from datetime import timedelta

from .calendar import today

VISIT = re.compile(
    r"\b(?:visited|went to|called on|met)\b|വീട്ടിൽ\s*(?:പോയി|ചെന്നു)|സന്ദർശിച്ചു|(?:घर|मुलाकात).*(?:गई|गया|गए|हुई|की)",
    re.IGNORECASE,
)
DAYS = [(0, r"\btoday\b|ഇന്ന്|ഇന്നു|आज"), (-1, r"\byesterday\b|ഇന്നലെ")]
ONSET = re.compile(r"\bsince\s+yesterday\b|ഇന്നലെ\s*മുതൽ|कल\s*से", re.IGNORECASE)
TOMORROW = re.compile(r"\btomorrow\b|നാളെ", re.IGNORECASE)
RETURN_VISIT = re.compile(
    r"\b(?:return|visit again|go back|follow[- ]?up)\b|വീണ്ടും\s+(?:പോക|വര)",
    re.IGNORECASE,
)
NEGATED = re.compile(
    r"\b(?:not|never|don't|cannot|can't|won't)\b|പോകേണ്ട|വരേണ്ട", re.IGNORECASE
)


def ground_visit(fields, text):
    if fields.intent not in {"record_visit", "update_draft"}:
        return fields
    candidates = set()
    for clause in re.split(
        r"[.!?।;\n]|\s+(?:but|whereas)\s+", text, flags=re.IGNORECASE
    ):
        if not VISIT.search(clause):
            continue
        clause = ONSET.sub("", clause)
        # Hindi kal can mean yesterday or tomorrow. A completed visit verb disambiguates.
        if re.search(r"कल", clause):
            candidates.add(-1)
        for offset, word in DAYS:
            if re.search(word, clause, re.IGNORECASE):
                candidates.add(offset)
    if len(candidates) == 1:
        return fields.model_copy(
            update={"visit_day": today() + timedelta(days=candidates.pop())}
        )
    if len(candidates) > 1:
        return fields.model_copy(update={"visit_day": None})
    return fields


def ground_followup(fields, text):
    """Resolve an explicit tomorrow relative to Kolkata, independently of the LLM."""
    tomorrow = today() + timedelta(days=1)
    if fields.intent == "list_followups" and TOMORROW.search(text):
        return fields.model_copy(update={"due_day": tomorrow})
    if (
        fields.intent in {"create_followup", "reschedule_followup"}
        and TOMORROW.search(text)
        and not NEGATED.search(text)
    ):
        return fields.model_copy(update={"due_day": tomorrow})
    if fields.intent == "record_visit" and fields.requested_follow_up is True:
        clauses = re.split(r"[.!?।;\n]", text)
        if any(
            TOMORROW.search(clause)
            and RETURN_VISIT.search(clause)
            and not NEGATED.search(clause)
            for clause in clauses
        ):
            return fields.model_copy(update={"due_day": tomorrow})
    return fields
