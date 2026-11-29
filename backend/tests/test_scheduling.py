from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest

from app.calendar import today
from app.config import now, uid
from app.conversations import decide, new_session, process
from app.directory import issue_scope, worker_for
from app.errors import Problem
from app.graph import compile_graph
from app.models import ConversationIn, Extraction, Turn
from app.sample import EN_VISIT
from app.storage import db


def setup():
    worker = worker_for(db, issue_scope(db))
    return new_session(db, worker, ConversationIn(mode="sample"))


def step(s, text, graph):
    return process(
        db, graph, s, Turn(text=text, revision=s["revision"], client_turn_id=uid())
    )


def confirm(s):
    return decide(db, s, s["revision"], s["pending_action"]["id"], True)


def test_schedule_changes_require_approval(monkeypatch):
    graph = compile_graph(db)
    tomorrow = today() + timedelta(days=1)

    def interpreter(text):
        return {
            "schedule": Extraction(
                intent="create_followup",
                household="Lakshmi",
                due_day=tomorrow,
                due_time="08:30",
            ),
            "move": Extraction(intent="reschedule_followup", due_time="10:00"),
            "complete": Extraction(intent="complete_followup"),
        }[text]

    monkeypatch.setattr("app.graph.sample_extract", interpreter)
    s = step(setup(), "schedule", graph)
    s = confirm(s)
    query = {"_id": s["result"]["record_id"], "worker_id": s["worker_id"]}
    original = db.records.find_one(query)
    assert original["report_type"] == "demo_followup"
    s = step(s, "move", graph)
    assert (
        db.records.find_one(query) == original
        and "08:30" in s["reply"]
        and "10:00" in s["reply"]
    )
    s = confirm(s)
    assert db.records.find_one(query)["followup"]["due_at_utc"].hour == 4
    s = step(s, "complete", graph)
    assert db.records.find_one(query)["followup"]["status"] == "scheduled"
    s = confirm(s)
    assert db.records.find_one(query)["followup"]["status"] == "completed"
    assert db.records.count_documents({"worker_id": s["worker_id"]}) == 1


def test_concurrent_confirm_and_expiry():
    graph = compile_graph(db)
    s = step(step(setup(), EN_VISIT, graph), "Tomorrow at nine AM", graph)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: confirm(dict(s)), range(4)))
    assert len({v["result"]["record_id"] for v in results}) == 1
    assert db.records.count_documents({"worker_id": s["worker_id"]}) == 1
    expired = step(step(setup(), EN_VISIT, graph), "Tomorrow at nine AM", graph)
    expired["pending_action"]["expires_at"] = now() - timedelta(seconds=1)
    with pytest.raises(Problem) as e:
        confirm(expired)
    assert e.value.status == 409
