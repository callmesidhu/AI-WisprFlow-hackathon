from pymongo import MongoClient

from . import config
from .errors import missing

client = MongoClient(config.MONGO_URI, tz_aware=True, serverSelectionTimeoutMS=3500)
db = client[config.DATABASE]


def indexes(database):
    database.workers.create_index("token_hash", unique=True)
    database.households.create_index([("worker_id", 1), ("display_name", 1)])
    database.sessions.create_index("expires_at", expireAfterSeconds=0)
    database.records.create_index([("worker_id", 1), ("operation_id", 1)], unique=True)
    database.records.create_index([("worker_id", 1), ("visit_at", -1)])
    database.records.create_index(
        [("worker_id", 1), ("household_id", 1), ("visit_at", -1)]
    )
    database.records.create_index(
        [("worker_id", 1), ("followup.status", 1), ("followup.due_at_utc", 1)]
    )


def scoped(collection, worker, identifier, **criteria):
    row = collection.find_one({"_id": identifier, "worker_id": worker, **criteria})
    if not row:
        raise missing()
    return row


def public(row):
    return {
        k: v
        for k, v in row.items()
        if k not in {"worker_id", "operation_id", "applied_operations", "token_hash"}
    }
