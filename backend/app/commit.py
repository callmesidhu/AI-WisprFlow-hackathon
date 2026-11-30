from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from .calendar import local_timestamp
from .config import now
from .directory import proposed_household
from .errors import stale


def commit_record(db, s):
    op = s["pending_action"]["id"]
    worker, draft, timestamp = s["worker_id"], s["draft"], now()
    kind = draft["kind"]
    due = (
        local_timestamp(draft["due_day"], draft["due_time"])
        if draft.get("due_time")
        else None
    )
    if kind in ("complete_followup", "reschedule_followup"):
        query = {"_id": draft["target_id"], "worker_id": worker}
        patch = {"followup.updated_at": timestamp, "updated_at": timestamp}
        if kind == "reschedule_followup":
            patch["followup.due_at_utc"] = due
        else:
            patch.update(
                {"followup.status": "completed", "followup.completed_at": timestamp}
            )
        row = db.records.find_one_and_update(
            {
                **query,
                "revision": draft["target_revision"],
                "followup.status": "scheduled",
            },
            {
                "$set": patch,
                "$inc": {"revision": 1},
                "$addToSet": {"applied_operations": op},
            },
            return_document=ReturnDocument.AFTER,
        )
        if not row:
            row = db.records.find_one({**query, "applied_operations": op})
        if not row:
            raise stale()
        return row
    if draft.get("new_household"):
        household = proposed_household(worker, draft["household_name"], draft["area"])
        db.households.update_one(
            {"_id": household["_id"], "worker_id": worker},
            {"$setOnInsert": household},
            upsert=True,
        )
    visit_day = draft.get("visit_day")
    row = {
        "_id": op,
        "operation_id": op,
        "worker_id": worker,
        "kind": kind,
        "mode": s["mode"],
        "revision": 1,
        "household_id": draft["household_id"],
        "household_name": draft["household_name"],
        "area": draft["area"],
        "canonical_language": "en",
        "source_locale": s["source_locale"],
        "status": "confirmed",
        "report_type": "demo_visit_record" if visit_day else "demo_followup",
        "visit_at": local_timestamp(visit_day, draft.get("visit_time") or "00:00")
        if visit_day
        else None,
        "visit_time_precision": "minute" if draft.get("visit_time") else "day",
        "visit_day": visit_day,
        "observations": draft.get("observations", []),
        "health_centre_visited": draft.get("health_centre_visited"),
        "requested_follow_up": bool(due),
        "created_at": timestamp,
        "confirmed_at": timestamp,
        "updated_at": timestamp,
    }
    if due:
        row["followup"] = {
            "id": op,
            "household_id": row["household_id"],
            "due_at_utc": due,
            "timezone": "Asia/Kolkata",
            "reason_en": draft.get("reason_en") or "Follow-up household visit",
            "status": "scheduled",
            "notification_status": "in_app",
            "updated_at": timestamp,
            "completed_at": None,
        }
    try:
        db.records.insert_one(row)
    except DuplicateKeyError:
        row = db.records.find_one({"worker_id": worker, "operation_id": op})
        if not row:
            raise stale()
    return row
