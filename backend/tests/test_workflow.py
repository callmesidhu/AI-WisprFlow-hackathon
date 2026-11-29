from uuid import uuid4

import pytest
from app.sample import SAMPLES

BASE = "/api/v1"


def begin(api, locale="en-IN"):
    return api.post(
        BASE + "/conversations", json={"mode": "sample", "preferred_locale": locale}
    ).json()


def turn(api, s, text, **overrides):
    return api.post(
        f"{BASE}/conversations/{s['_id']}/turns",
        json={
            "client_turn_id": uuid4().hex,
            "input_locale": s["preferred_locale"],
            "revision": s["revision"],
            "text": text,
            "proposal_id": (s.get("pending_action") or {}).get("id"),
            **overrides,
        },
    )


@pytest.mark.parametrize("locale", list(SAMPLES))
def test_full_journey(api, locale):
    phrases = SAMPLES[locale]
    s = turn(api, begin(api, locale), phrases[0]).json()
    assert s["state"] == "needs_clarification"
    s = turn(api, s, phrases[1]).json()
    old = s
    assert s["state"] == "awaiting_confirmation"
    s = turn(api, s, phrases[2]).json()
    assert s["draft"]["due_time"].startswith("10:00")
    followup = next(field for field in s["review_fields"] if field["key"] == "followup")
    assert followup["changed"] and "09:00 IST" in followup["previous"]
    assert "10:00 IST" in followup["value"]
    assert (
        api.get(f"{BASE}/conversations/{s['_id']}").json()["review_fields"]
        == s["review_fields"]
    )
    assert turn(api, old, phrases[3]).status_code == 409
    assert not api.get(BASE + "/reports").json()
    saved = turn(api, s, phrases[3]).json()
    assert saved["state"] == "saved"
    assert not saved["review_fields"]
    assert turn(api, s, phrases[3]).json()["result"] == saved["result"]
    assert len(api.get(BASE + "/reports").json()) == 1
    path = BASE + "/reports/" + saved["result"]["record_id"]
    record = api.get(path).json()
    assert (
        record["canonical_language"] == "en"
        and record["health_centre_visited"] is False
    )
    assert record["observations"][0]["reported_by"] == "family"
    assert "04:30:00" in record["followup"]["due_at_utc"]
    assert "बुखार" in turn(api, saved, phrases[4]).json()["reply"]
    s = api.get(f"{BASE}/conversations/{s['_id']}").json()
    assert "Anjali" in turn(api, s, phrases[5]).json()["reply"]
    assert api.get(path).json() == record
    assert api.get(BASE + "/dashboard").json()["visits_today"] == 1


def test_quick_report_cancel_and_save(api):
    s = begin(api)
    phrase = "Visited Lakshmi today, routine check-in, no follow-up requested."
    s = turn(api, s, phrase).json()
    path = f"{BASE}/conversations/{s['_id']}"
    assert (
        api.post(
            path + "/cancel",
            json={"revision": s["revision"], "proposal_id": s["pending_action"]["id"]},
        ).json()["state"]
        == "canceled"
    )
    s = turn(api, api.get(path).json(), phrase).json()
    assert (
        api.post(
            path + "/confirm",
            json={"revision": s["revision"], "proposal_id": s["pending_action"]["id"]},
        ).json()["state"]
        == "saved"
    )
    assert api.get(BASE + "/followups").json() == []
