import csv
from datetime import timedelta
from io import StringIO
from uuid import uuid4

from app.calendar import today
from app.models import Extraction


def test_open_dialogue_saved_visit_and_exports(api, monkeypatch):
    thoughts = iter(
        [
            Extraction(intent="conversation", message="Hello! What can I help with?"),
            Extraction(
                intent="create_followup",
                due_day=today() + timedelta(days=1),
                due_time="09:00",
            ),
            Extraction(intent="create_followup", household="Arya"),
            Extraction(
                intent="conversation",
                message="We can keep that reminder while we talk.",
            ),
            Extraction(
                intent="record_visit",
                household="Arya",
                visit_day=today() - timedelta(days=1),
                observations=[
                    {
                        "text_en": "Arya's mother reported a fever.",
                        "reported_by": "family",
                    }
                ],
            ),
            Extraction(intent="export_report"),
        ]
    )
    monkeypatch.setattr("app.graph.extract", lambda *_: next(thoughts))
    session = api.post("/api/v1/conversations", json={"mode": "live"}).json()
    base = f"/api/v1/conversations/{session['_id']}"

    def turn(text):
        nonlocal session
        reply = api.post(
            base + "/turns",
            json={
                "text": text,
                "client_turn_id": uuid4().hex,
                "revision": session["revision"],
                "proposal_id": (session["pending_action"] or {}).get("id"),
            },
        )
        assert reply.is_success, reply.text
        session = reply.json()
        return session

    assert turn("Hello")["reply"].startswith("Hello!")
    assert (
        turn("Set a follow-up tomorrow at 9 am")["reply"]
        == "Who should I set that follow-up for?"
    )
    assert turn("For Arya")["state"] == "awaiting_confirmation"
    assert not api.get("/api/v1/households?q=Arya").json()
    assert turn("Thanks for your help")["reply"].startswith("We can")
    assert turn("Yes")["state"] == "saved"
    assert api.get("/api/v1/households?q=Arya").json()[0]["display_name"] == "Arya"
    assert (
        turn("Yesterday I visited Arya. Her mother reported fever.")["state"]
        == "awaiting_confirmation"
    )
    assert turn("Yes")["state"] == "saved"
    assert "PDF" in turn("Export this report as a PDF")["reply"]
    result = session["active_report_id"]
    path = f"/api/v1/reports/{result}/export"
    sheet = api.get(path + "/csv")
    rows = list(csv.reader(StringIO(sheet.text.lstrip("\ufeff"))))
    assert ["Household", "Arya"] in rows
    assert ["Observation (family)", "Arya's mother reported a fever."] in rows
    assert "Print / Save as PDF" in api.get(path + "/print").text
