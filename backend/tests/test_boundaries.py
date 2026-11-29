import pytest
from fastapi.testclient import TestClient

from app.directory import issue_scope, worker_for
from app.drafts import prepare
from app.errors import Problem
from app.main import app
from app.models import Extraction
from app.storage import db
from app.voice import check_audio


def test_scopes_and_invalid_origin(api):
    s = api.post("/api/v1/conversations", json={}).json()
    with TestClient(app) as other:
        assert other.get("/api/v1/reports").status_code == 401
        other.post("/api/v1/demo/session")
        assert other.get("/api/v1/conversations/" + s["_id"]).status_code == 404
    assert (
        api.post(
            "/api/v1/demo/session", headers={"Origin": "https://unrelated.example"}
        ).status_code
        == 403
    )


def test_ambiguity():
    worker = worker_for(db, issue_scope(db))
    draft, issue = prepare(
        db,
        {"worker_id": worker, "preferred_locale": "en-IN"},
        Extraction(intent="record_visit", household="Radha"),
    )
    assert (
        "North lane" in issue and "South lane" in issue and "household_id" not in draft
    )


def test_provider_absence(api):
    state = api.get("/api/v1/capabilities").json()
    assert not state["live"]
    result = api.post(
        "/api/v1/speech/synthesize", json={"text": "Good morning.", "locale": "en-IN"}
    )
    assert (
        result.status_code == 503 and result.json()["code"] == "PROVIDER_NOT_CONFIGURED"
    )
    with pytest.raises(Problem):
        check_audio(b"not audio")
