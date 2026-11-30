from .commit import commit_record
from .config import SESSION_TTL, now, uid
from .errors import Problem, stale
from .language import words
from .sample import norm
from .storage import scoped

APPROVE = {
    norm(s)
    for s in [
        "yes save it",
        "yes save",
        "save it",
        "confirm and save",
        "അതെ സേവ് ചെയ്യൂ",
        "അതെ സേവ് ചെയ്യുക",
        "हाँ सहेजें",
        "हाँ सेव करो",
        "അതെ സേവ് ചെയ്യു",
    ]
}
CANCEL = {
    norm(s) for s in ["cancel", "don't save", "discard it", "റദ്ദാക്കൂ", "റദ്ദാക്കുക", "रद्द करें"]
}
SHORT_APPROVAL = {
    norm(text) for text in ("yes", "yes please", "അതെ", "സേവ് ചെയ്യൂ", "हाँ", "सहेजें")
}


def new_session(db, worker, params):
    locale = params.preferred_locale
    s = {
        "_id": uid(),
        "worker_id": worker,
        "mode": params.mode,
        "preferred_locale": locale,
        "reply_locale": locale,
        "source_locale": locale,
        "state": "ready",
        "revision": 0,
        "draft": None,
        "pending_action": None,
        "result": None,
        "turns": [],
        "recent_ids": [],
        "reply": words(
            locale,
            "Hi, I’m AshaSathi. How can I help?",
            "നമസ്കാരം, ഞാൻ ആശാസാഥി. എങ്ങനെ സഹായിക്കാം?",
            "नमस्ते, मैं आशासाथी हूँ। कैसे मदद करूँ?",
        ),
        "updated_at": now(),
        "expires_at": now() + SESSION_TTL,
    }
    db.sessions.insert_one(s)
    return s


def change(db, s, changes, text=None, turn_id=None):
    stamp = now()
    turns = list(s["turns"])
    if text:
        turns.append({"role": "worker", "text": text})
    turns.append({"role": "assistant", "text": changes["reply"]})
    if changes.get("pending_action") is None:
        changes = {**changes, "review_fields": [], "review_prompt": None}
    patch = {
        **changes,
        "turns": turns[-12:],
        "updated_at": stamp,
        "expires_at": stamp + SESSION_TTL,
        "recent_ids": (s["recent_ids"] + ([turn_id] if turn_id else []))[-12:],
    }
    ok = db.sessions.update_one(
        {
            "_id": s["_id"],
            "worker_id": s["worker_id"],
            "revision": s["revision"],
            "state": s["state"],
        },
        {"$set": patch, "$inc": {"revision": 1}},
    )
    if not ok.matched_count:
        raise stale()
    return {**s, **patch, "revision": s["revision"] + 1}


def decide(db, s, revision, op, approve, text=None, turn_id=None):
    pending = s.get("pending_action") or {}
    if approve and s.get("last_operation") == op and op:
        return s
    if (
        s["revision"] != revision
        or not op
        or pending.get("id") != op
        or pending.get("revision") != revision
    ):
        raise stale()
    if s["state"] != "committing":
        if s["state"] != "awaiting_confirmation" or pending["expires_at"] <= now():
            raise stale()
        if not approve:
            return discard(db, s, text, turn_id)
        lock = db.sessions.update_one(
            {
                "_id": s["_id"],
                "worker_id": s["worker_id"],
                "revision": revision,
                "state": "awaiting_confirmation",
            },
            {"$set": {"state": "committing"}},
        )
        if not lock.matched_count:
            return decide_after_race(db, s, op, revision)
        s = {**s, "state": "committing"}
    elif not approve:
        raise stale()
    try:
        row = commit_record(db, s)
    except Problem:
        change(
            db,
            s,
            {
                "state": "needs_clarification",
                "pending_action": None,
                "draft": None,
                "reply": "The reminder changed. Please request the change again.",
            },
        )
        raise
    locale = s["preferred_locale"]
    result = {
        "record_id": row["_id"],
        "followup_id": (row.get("followup") or {}).get("id"),
        "kind": row["kind"],
    }
    patch = {
        "state": "saved",
        "pending_action": None,
        "draft": None,
        "result": result,
        "active_household_id": row["household_id"],
        "last_operation": op,
        "reply_locale": locale,
        "reply": (
            words(
                locale,
                "I saved the visit and added the follow-up.",
                "സന്ദർശനം രേഖപ്പെടുത്തി, തുടർസന്ദർശനവും ചേർത്തു.",
                "मैंने मुलाकात सहेज दी और अनुवर्ती मुलाकात जोड़ दी।",
            )
            if s["draft"]["kind"] == "record_visit" and row.get("followup")
            else words(
                locale,
                "I added the follow-up to your schedule.",
                "തുടർസന്ദർശനം നിങ്ങളുടെ പട്ടികയിൽ ചേർത്തു.",
                "मैंने अनुवर्ती मुलाकात आपकी सूची में जोड़ दी।",
            )
            if s["draft"]["kind"] == "create_followup"
            else words(
                locale,
                "Done. I saved that in your notebook.",
                "പുസ്തകത്തിൽ രേഖപ്പെടുത്തി.",
                "हो गया। मैंने इसे आपकी पुस्तिका में सहेज दिया।",
            )
        ),
    }
    if row["kind"] == "record_visit":
        patch["active_report_id"] = row["_id"]
    try:
        return change(db, s, patch, text, turn_id)
    except Problem:
        current = scoped(db.sessions, s["worker_id"], s["_id"])
        if current.get("last_operation") == op:
            return current
        raise


def decide_after_race(db, s, op, revision):
    current = scoped(db.sessions, s["worker_id"], s["_id"])
    if current["state"] == "committing" or current.get("last_operation") == op:
        return decide(db, current, revision, op, True)
    raise stale()


def discard(db, s, text=None, turn_id=None):
    if s["state"] == "committing":
        raise stale()
    return change(
        db,
        s,
        {
            "state": "canceled",
            "pending_action": None,
            "draft": None,
            "result": None,
            "reply_locale": s["preferred_locale"],
            "reply": words(
                s["preferred_locale"],
                "Draft discarded.",
                "കരട് ഉപേക്ഷിച്ചു.",
                "मसौदा रद्द किया गया।",
            ),
        },
        text,
        turn_id,
    )


def process(db, graph, s, turn):
    if turn.client_turn_id in s["recent_ids"]:
        return s
    if turn.source == "microphone" and turn.reply_locale and s["mode"] == "live":
        s = {**s, "preferred_locale": turn.reply_locale}
    approval = norm(turn.text)
    if approval in APPROVE or (
        approval in SHORT_APPROVAL
        and (s.get("pending_action") or {}).get("id") == turn.proposal_id
        and turn.proposal_id is not None
    ):
        return decide(
            db, s, turn.revision, turn.proposal_id, True, turn.text, turn.client_turn_id
        )
    if turn.revision != s["revision"] or s["state"] == "committing":
        raise stale()
    if norm(turn.text) in CANCEL:
        return discard(db, s, turn.text, turn.client_turn_id)
    changes = graph.invoke({"session": s, "text": turn.text})["changes"]
    changes.setdefault("reply_locale", s["preferred_locale"])
    changes["result"] = None
    if not s.get("draft") or (changes.get("draft") or {}).get("kind") != (
        s.get("draft") or {}
    ).get("kind"):
        changes["source_locale"] = turn.input_locale
    return change(db, s, changes, turn.text, turn.client_turn_id)
