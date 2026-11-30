import secrets
from hashlib import sha256

from .config import now, uid
from .errors import Problem

FIXTURES = [
    ("Anjali", "River lane", ["അഞ്ജലി", "अंजलि"]),
    ("Lakshmi", "Garden lane", ["ലക്ഷ്മി", "लक्ष्मी"]),
    ("Meera", "Hill lane", ["മീര", "मीरा"]),
    ("Radha", "North lane", ["രാധ", "राधा"]),
    ("Radha", "South lane", ["രാധ", "राधा"]),
]


def digest(token):
    return sha256(token.encode()).hexdigest()


def proposed_household(worker, name, area=None):
    name = " ".join(name.split())
    area = " ".join((area or "").split())
    identifier = digest(f"{worker}\0{name.casefold()}\0{area.casefold()}")[:32]
    return {
        "_id": identifier,
        "worker_id": worker,
        "display_name": name,
        "area": area,
        "aliases": [],
    }


def issue_scope(db):
    token = secrets.token_urlsafe(32)
    worker = uid()
    db.households.insert_many(
        [
            {
                "_id": uid(),
                "worker_id": worker,
                "display_name": name,
                "area": area,
                "aliases": aliases,
            }
            for name, area, aliases in FIXTURES
        ]
    )
    db.workers.insert_one(
        {
            "_id": worker,
            "token_hash": digest(token),
            "display_name": "Devika",
            "timezone": "Asia/Kolkata",
            "created_at": now(),
        }
    )
    return token


def worker_for(db, token):
    worker = db.workers.find_one({"token_hash": digest(token or "")}, {"_id": 1})
    if not worker:
        raise Problem(401, "SESSION_REQUIRED", "Open a fictional notebook to continue.")
    return worker["_id"]


def resolve(db, worker, name, area=None):
    if not name:
        return []
    rows = db.households.find({"worker_id": worker}, {"worker_id": 0})
    return [
        r
        for r in rows
        if name.casefold() in [v.casefold() for v in [r["display_name"], *r["aliases"]]]
        and (not area or area.casefold() == r["area"].casefold())
    ]
