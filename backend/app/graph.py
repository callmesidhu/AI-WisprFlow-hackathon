import re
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
from .weather import weather_reply


def ground_request(fields, text, draft):
    """Keep earlier scheduling details when the worker answers with just a name."""
    pending = draft or {}
    if pending.get("kind") in {"create_followup", "record_visit"} and not pending.get(
        "household"
    ):
        answer = re.fullmatch(
            r"(?:for|it's|it is)\s+([^,.!?\d]{1,80})[.!]?", text.strip(), re.IGNORECASE
        )
        if (
            fields.household
            and fields.intent in {"create_followup", "record_visit", "update_draft"}
            and len(text.split()) <= 4
        ):
            return Extraction(
                intent="update_draft", household=fields.household, area=fields.area
            )
        if answer and len(answer[1].split()) <= 3:
            return Extraction(intent="update_draft", household=answer[1].strip())
    if fields.intent == "create_followup" and fields.due_time is None:
        clocks = re.findall(
            r"\b(\d{1,2}(?::\d{2})?)\s*([ap])\.?m\b", text, re.IGNORECASE
        )
        if len(clocks) == 1:
            digits, meridian = clocks[0]
            parsed = clock_answer(f"{digits} {meridian}m", {"kind": "create_followup"})
            if parsed:
                return fields.model_copy(update={"due_time": parsed.due_time})
    return fields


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
            fields = ground_request(
                extract(text, session, directory), text, session.get("draft")
            )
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
            "Does that look right? I can save it.",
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

    def keep_draft(session):
        pending = session.get("pending_action")
        return {
            "state": session["state"] if session.get("draft") else "ready",
            "pending_action": {**pending, "revision": session["revision"] + 1}
            if pending
            else None,
            "review_prompt": None,
        }

    def retrieve(s):
        return {
            "changes": {
                **keep_draft(s["session"]),
                **answer(db, s["session"], s["extraction"]),
            }
        }

    def chat(s):
        session = s["session"]
        locale, fields = session["preferred_locale"], s["extraction"]
        if fields.intent == "weather":
            city = fields.city
            if city and city.casefold() not in s["text"].casefold():
                city = None
            reply = weather_reply(city, locale)
        else:
            reply = fields.message or words(
                locale,
                "I’m here. Could you say a little more about what you need?",
                "ഞാൻ കേൾക്കുന്നു. കുറച്ചുകൂടി വിശദമായി പറയാമോ?",
                "मैं सुन रहा हूँ। थोड़ा और बता सकते हैं?",
            )
        return {"changes": {**keep_draft(session), "reply": reply}}

    def route(s):
        intent = s["extraction"].intent
        if intent in (
            "get_visit_history",
            "translate_report",
            "read_report",
            "export_report",
            "list_followups",
        ):
            return "retrieve"
        return "chat" if intent in ("conversation", "weather", "help") else "validate"

    flow = StateGraph(State)
    for name, node in [
        ("interpret", interpret),
        ("validate", validate),
        ("retrieve", retrieve),
        ("chat", chat),
    ]:
        flow.add_node(name, node)
    flow.add_edge(START, "interpret")
    flow.add_conditional_edges("interpret", route, ["validate", "retrieve", "chat"])
    for end in ["validate", "retrieve", "chat"]:
        flow.add_edge(end, END)
    return flow.compile()
