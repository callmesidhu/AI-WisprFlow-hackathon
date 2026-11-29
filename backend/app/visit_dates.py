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


def ground_visit(fields, text):
    if fields.intent not in {"record_visit", "update_draft"}:
        return fields
    candidates = set()
    for clause in re.split(r"[.!?।;\n]|\s+(?:but|whereas)\s+", text, flags=re.IGNORECASE):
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
