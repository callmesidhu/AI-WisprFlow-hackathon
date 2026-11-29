from .calendar import display_time, followups
from .directory import resolve
from .language import words
from .review import report_text
from .storage import scoped


def answer(db, session, fields):
    worker, locale = session["worker_id"], session["preferred_locale"]
    lang = lambda a, b, c: words(locale, a, b, c)
    empty = lang(
        "No matching entries in your notebook.",
        "പുസ്തകത്തിൽ രേഖകളില്ല.",
        "आपकी पुस्तिका में कोई मेल खाती प्रविष्टि नहीं है।",
    )
    target = None
    if fields.household:
        matches = resolve(db, worker, fields.household, fields.area)
        if len(matches) != 1:
            return {
                "reply": lang(
                    "Please repeat the household and lane.",
                    "വീടും പ്രദേശവും വീണ്ടും പറയൂ.",
                    "घर और गली फिर बताएं।",
                )
                + " "
                + ", ".join(h["area"] for h in matches)
            }
        target = matches[0]["_id"]
    if fields.intent == "list_followups":
        rows = followups(db, worker, fields.due_day, "scheduled", target, limit=10)
        result = {
            "reply": "\n".join(
                f"{r['household_name']} · {r['area']} · {display_time(r['due_at_utc'])}"
                for r in rows
            )
            or empty
        }
        result["active_household_id"] = (
            rows[0]["household_id"] if len(rows) == 1 else None
        )
        return result
    if fields.intent == "get_visit_history":
        query = {"worker_id": worker, "kind": "record_visit"}
        target = target or session.get("active_household_id")
        if not target:
            return {
                "reply": lang(
                    "Which household's visit history?",
                    "ഏത് വീട്ടിലെ സന്ദർശന വിവരങ്ങൾ?",
                    "किस घर की पिछली मुलाकात?",
                )
            }
        row = db.records.find_one(
            {**query, "household_id": target}, sort=[("visit_at", -1)]
        )
    else:
        if not session.get("active_report_id"):
            return {"reply": empty}
        row = scoped(
            db.records, worker, session["active_report_id"], kind="record_visit"
        )
    if not row:
        return {"reply": empty}
    language = fields.target_locale or locale
    return {
        "reply": report_text(row, language),
        "reply_locale": language,
        "active_report_id": row["_id"],
        "active_household_id": row["household_id"],
    }
