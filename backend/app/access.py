from fastapi import Cookie

from .directory import worker_for
from .storage import db


def worker(asha_scope: str | None = Cookie(default=None)):
    return worker_for(db, asha_scope)
