from datetime import UTC, datetime, time, timedelta

from .config import IST, now


def today():
    return now().astimezone(IST).date()


def local_timestamp(day, clock="00:00"):
    return datetime.combine(
        datetime.fromisoformat(str(day)).date(), time.fromisoformat(str(clock)), IST
    ).astimezone(UTC)


def day_window(day):
    start = local_timestamp(day)
    return {"$gte": start, "$lt": start + timedelta(days=1)}


def display_time(value):
    return value.astimezone(IST).strftime("%d %b %Y, %H:%M IST")


def followups(
    db, worker, day=None, status=None, household_id=None, limit=100, offset=0
):
    query = {"worker_id": worker, "followup.id": {"$exists": True}}
    if day:
        query["followup.due_at_utc"] = day_window(day)
    if status:
        query["followup.status"] = status
    if household_id:
        query["household_id"] = household_id
    return [
        {
            **row["followup"],
            "record_id": row["_id"],
            "revision": row["revision"],
            "household_name": row["household_name"],
            "area": row["area"],
        }
        for row in db.records.find(query)
        .sort("followup.due_at_utc", 1)
        .skip(offset)
        .limit(limit)
    ]
