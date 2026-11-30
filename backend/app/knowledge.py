from datetime import timedelta

from .calendar import display_time, followups, today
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
        tomorrow = fields.due_day == today() + timedelta(days=1)
        if not rows:
            return {
                "reply": lang(
                    "You don’t have any follow-ups scheduled for tomorrow.",
                    "നാളേക്ക് തുടർസന്ദർശനങ്ങളൊന്നും നിശ്ചയിച്ചിട്ടില്ല.",
                    "कल के लिए आपकी कोई अनुवर्ती मुलाकात तय नहीं है।",
                )
                if tomorrow
                else lang(
                    "I didn’t find any scheduled follow-ups for that request.",
                    "ഈ ആവശ്യത്തിന് തുടർസന്ദർശനങ്ങളൊന്നും കണ്ടെത്തിയില്ല.",
                    "इस अनुरोध के लिए कोई तय अनुवर्ती मुलाकात नहीं मिली।",
                )
            }
        result = {
            "reply": lang(
                "Here’s what’s on your schedule:",
                "നിങ്ങളുടെ പട്ടികയിൽ ഇതാണ്:",
                "आपकी सूची में ये मुलाकातें हैं:",
            )
            + "\n"
            + "\n".join(
                " · ".join(
                    filter(
                        None,
                        [r["household_name"], r["area"], display_time(r["due_at_utc"])],
                    )
                )
                for r in rows
            )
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
    elif fields.intent == "export_report":
        query = {"worker_id": worker, "kind": "record_visit"}
        if target:
            query["household_id"] = target
        elif session.get("active_report_id"):
            query["_id"] = session["active_report_id"]
        row = db.records.find_one(query, sort=[("visit_at", -1)])
        if not row:
            return {
                "reply": lang(
                    "There’s no saved report to export yet.",
                    "ഇതുവരെ സൂക്ഷിച്ച റിപ്പോർട്ടൊന്നുമില്ല.",
                    "अभी निर्यात करने के लिए कोई सहेजी हुई रिपोर्ट नहीं है।",
                )
            }
        return {
            "active_report_id": row["_id"],
            "reply": lang(
                "I found the saved report. Open it to print a PDF or download a spreadsheet.",
                "സൂക്ഷിച്ച റിപ്പോർട്ട് കണ്ടെത്തി. PDF അല്ലെങ്കിൽ CSV ലഭിക്കാൻ അത് തുറക്കൂ.",
                "सहेजी गई रिपोर्ट मिल गई। PDF या स्प्रेडशीट के लिए इसे खोलें।",
            ),
        }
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
