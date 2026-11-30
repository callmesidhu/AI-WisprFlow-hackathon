from .calendar import display_time, followups, local_timestamp, today
from .config import IST, now
from .directory import proposed_household, resolve
from .language import words


def prepare(db, session, fields):
    worker, locale = session["worker_id"], session["preferred_locale"]
    local = lambda en, ml, hi: words(locale, en, ml, hi)
    facts = fields.model_dump(mode="json", exclude_none=True)
    intent = facts.pop("intent")
    facts.pop("message", None)
    facts.pop("city", None)
    draft = (
        dict(session.get("draft") or {})
        if intent == "update_draft"
        else {"kind": intent}
    )
    if not draft.get("kind"):
        return {}, local(
            "Describe a visit first.", "ആദ്യം സന്ദർശനം വിവരിക്കൂ.", "पहले मुलाकात का विवरण दें।"
        )
    if "household" in facts and facts["household"] != draft.get("household"):
        for key in [
            "area",
            "household_id",
            "household_name",
            "target_id",
            "target_revision",
        ]:
            draft.pop(key, None)
    draft.update(facts)
    if (
        not draft.get("household")
        and intent in ("reschedule_followup", "complete_followup")
        and session.get("active_household_id")
    ):
        active = db.households.find_one(
            {"_id": session["active_household_id"], "worker_id": worker}
        )
        if active:
            draft.update(household=active["display_name"], area=active["area"])
    matches = resolve(db, worker, draft.get("household"), draft.get("area"))
    kind = draft["kind"]
    if not draft.get("household"):
        return draft, (
            local(
                "Who should I set that follow-up for?",
                "ആർക്കാണ് തുടർസന്ദർശനം നിശ്ചയിക്കേണ്ടത്?",
                "यह अनुस्मारक किसके लिए रखूँ?",
            )
            if kind != "record_visit"
            else local(
                "Whose home did you visit?", "ആരുടെ വീടാണ് സന്ദർശിച്ചത്?", "आप किसके घर गए थे?"
            )
        )
    if (
        not matches
        and session["mode"] == "live"
        and kind in ("record_visit", "create_followup")
    ):
        matches = [proposed_household(worker, draft["household"], draft.get("area"))]
        draft["new_household"] = True
    else:
        draft.pop("new_household", None)
    if len(matches) != 1:
        options = ", ".join(h["area"] for h in matches)
        return draft, local(
            "I need one more detail to pick the right household. Which area is it in?",
            "ഏത് വീടും ഏത് പ്രദേശവും?",
            "कौन सा घर और कौन सी गली?",
        ) + " " + options
    h = matches[0]
    draft.update(
        household_id=h["_id"], household_name=h["display_name"], area=h["area"]
    )
    if kind == "record_visit":
        if not draft.get("visit_day") or draft["visit_day"] > today().isoformat():
            return draft, local(
                "Which day did you visit?", "ഏത് ദിവസമാണ് സന്ദർശിച്ചത്?", "किस दिन मुलाकात हुई?"
            )
        if not draft.get("observations"):
            return draft, local(
                "What did you or the family report?",
                "എന്താണ് അറിയിച്ചത്?",
                "आपने या परिवार ने क्या बताया?",
            )
    if kind in ("reschedule_followup", "complete_followup"):
        tasks = followups(db, worker, status="scheduled", household_id=h["_id"])
        task = next(
            (t for t in tasks if t["record_id"] == draft.get("target_id")), None
        )
        if not task and len(tasks) == 1 and not draft.get("target_id"):
            task = tasks[0]
        if not task:
            draft["choices"] = [t["record_id"] for t in tasks[:10]]
            options = "\n".join(
                f"{i + 1}. {display_time(t['due_at_utc'])}"
                for i, t in enumerate(tasks[:10])
            )
            return draft, (
                local(
                    "Choose a reminder number.",
                    "ഒരു നമ്പർ തിരഞ്ഞെടുക്കൂ.",
                    "अनुस्मारक संख्या चुनें।",
                )
                + "\n"
                + options
                if tasks
                else local(
                    "No scheduled reminder for this household.",
                    "ഈ വീട്ടിൽ തുടർസന്ദർശനം ഇല്ല.",
                    "इस घर के लिए कोई अनुस्मारक नहीं है।",
                )
            )
        draft.update(
            target_id=task["record_id"],
            target_revision=task["revision"],
            previous_time=display_time(task["due_at_utc"]),
        )
        draft.pop("choices", None)
        if kind == "complete_followup":
            draft["due_day"], draft["due_time"] = (
                task["due_at_utc"].astimezone(IST).strftime("%Y-%m-%d %H:%M").split()
            )
        elif "due_day" not in draft and draft.get("due_time"):
            draft["due_day"] = task["due_at_utc"].astimezone(IST).date().isoformat()
        draft.setdefault("reason_en", task["reason_en"])
    if draft.get("requested_follow_up") is False and kind == "record_visit":
        for key in ["due_day", "due_time", "reason_en"]:
            draft.pop(key, None)
    if (
        kind in ("reschedule_followup", "create_followup")
        or draft.get("requested_follow_up")
        or draft.get("due_day")
    ):
        if not draft.get("due_day"):
            return draft, local(
                "Which day should the follow-up be?",
                "തുടർസന്ദർശനം ഏത് ദിവസമാണ്?",
                "अनुवर्ती मुलाकात किस दिन हो?",
            )
        if not draft.get("due_time"):
            return draft, local(
                "What time should I put in your notebook?",
                "എത്ര മണിക്ക് ഓർമ്മിപ്പിക്കണം?",
                "कितने बजे का समय रखूँ?",
            )
        if (
            kind != "complete_followup"
            and local_timestamp(draft["due_day"], draft["due_time"]) <= now()
        ):
            return draft, local(
                "Please give a future date and time.",
                "വരാനിരിക്കുന്ന തീയതിയും സമയവും പറയൂ.",
                "आगे की तारीख और समय बताएं।",
            )
    return draft, None
