from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from .clock_turn import clock_answer
from .config import PROPOSAL_TTL, now, uid
from .drafts import prepare
from .inference import extract
from .knowledge import answer
from .language import words
from .models import Extraction
from .review import review
from .sample import sample_extract


class State(TypedDict, total=False):
    session: dict
    text: str
    extraction: Extraction
    changes: dict


def compile_graph(db):
    def interpret(s):
        session, text = s["session"], s["text"]
        choices = (session.get("draft") or {}).get("choices") or []
        if text.isdecimal() and 1 <= int(text) <= len(choices):
            session = {
                **session,
                "draft": {**session["draft"], "target_id": choices[int(text) - 1]},
            }
            return {"session": session, "extraction": Extraction(intent="update_draft")}
        if session["mode"] == "sample":
            fields = sample_extract(text)
        elif clock := clock_answer(text, session.get("draft")):
            fields = clock
        else:
            directory = list(
                db.households.find(
                    {"worker_id": session["worker_id"]}, {"_id": 0, "worker_id": 0}
                )
            )
            fields = extract(text, session, directory)
        return {"extraction": fields}

    def validate(s):
        session = s["session"]
        locale = session["preferred_locale"]
        draft, issue = prepare(db, session, s["extraction"])
        if issue:
            return {
                "changes": {
                    "draft": draft,
                    "pending_action": None,
                    "state": "needs_clarification",
                    "reply": issue,
                }
            }
        previous = (
            session.get("draft") if s["extraction"].intent == "update_draft" else None
        )
        fields = review(draft, locale, session["mode"], previous)
        summary = "\n".join(field["value"] for field in fields)
        pending = {
            "id": uid(),
            "kind": draft["kind"],
            "revision": session["revision"] + 1,
            "expires_at": now() + PROPOSAL_TTL,
        }
        prompt = words(
            locale,
            "Save this exact change?",
            "ഈ മാറ്റം സേവ് ചെയ്യട്ടെ?",
            "क्या यह बदलाव सहेजें?",
        )
        return {
            "changes": {
                "draft": draft,
                "state": "awaiting_confirmation",
                "pending_action": pending,
                "review_fields": fields,
                "review_prompt": prompt,
                "reply": summary + "\n" + prompt,
            }
        }

    def retrieve(s):
        return {
            "changes": {
                **answer(db, s["session"], s["extraction"]),
                "state": "ready",
                "draft": None,
                "pending_action": None,
            }
        }

    def help_user(s):
        reply = words(
            s["session"]["preferred_locale"],
            "Describe a fictional visit or ask about follow-ups.",
            "ഒരു സാങ്കൽപ്പിക സന്ദർശനം വിവരിക്കൂ, അല്ലെങ്കിൽ തുടർസന്ദർശനങ്ങൾ ചോദിക്കൂ.",
            "एक काल्पनिक मुलाकात बताएं या अनुवर्ती मुलाकातों के बारे में पूछें।",
        )
        return {
            "changes": {
                "reply": reply,
                "state": "needs_clarification",
                "pending_action": None,
            }
        }

    def route(s):
        intent = s["extraction"].intent
        if intent in (
            "get_visit_history",
            "translate_report",
            "read_report",
            "list_followups",
        ):
            return "retrieve"
        return "help" if intent == "help" else "validate"

    flow = StateGraph(State)
    for name, node in [
        ("interpret", interpret),
        ("validate", validate),
        ("retrieve", retrieve),
        ("help", help_user),
    ]:
        flow.add_node(name, node)
    flow.add_edge(START, "interpret")
    flow.add_conditional_edges("interpret", route, ["validate", "retrieve", "help"])
    for end in ["validate", "retrieve", "help"]:
        flow.add_edge(end, END)
    return flow.compile()
