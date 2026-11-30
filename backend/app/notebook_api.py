from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi.responses import HTMLResponse

from .access import worker
from .calendar import day_window, followups, today
from .config import now
from .directory import issue_scope
from .models import LocaleIn
from .report_export import printable, spreadsheet
from .review import report_text
from .storage import db, public, scoped
from .views import TranslationView

router = APIRouter()


@router.post("/demo/session", status_code=201)
def sandbox(response: Response, request: Request):
    token = issue_scope(db)
    response.set_cookie(
        "asha_scope",
        token,
        httponly=True,
        samesite="strict",
        secure=request.url.scheme == "https",
        max_age=30 * 86400,
        path="/api/",
    )
    return {"worker": "Devika", "synthetic": True}


@router.post("/demo/reset")
def reset(response: Response, request: Request, w: str = Depends(worker)):
    # Only the worker selected by the opaque cookie is eligible for removal.
    for collection in (db.sessions, db.records, db.households):
        collection.delete_many({"worker_id": w})
    db.workers.delete_one({"_id": w})
    return sandbox(response, request)


@router.get("/dashboard")
def dashboard(w: str = Depends(worker)):
    tasks = {"worker_id": w, "followup.status": "scheduled"}
    return {
        "worker": "Devika",
        "today": str(today()),
        "visits_today": db.records.count_documents(
            {"worker_id": w, "kind": "record_visit", "visit_at": day_window(today())}
        ),
        "due_today": db.records.count_documents(
            {**tasks, "followup.due_at_utc": day_window(today())}
        ),
        "overdue": db.records.count_documents(
            {**tasks, "followup.due_at_utc": {"$lt": now()}}
        ),
        "next": next(iter(followups(db, w, status="scheduled", limit=1)), None),
    }


@router.get("/households")
def households(q: str = Query("", max_length=80), w: str = Depends(worker)):
    return [
        public(r)
        for r in db.households.find({"worker_id": w})
        if q.casefold()
        in " ".join([r["display_name"], r["area"], *r["aliases"]]).casefold()
    ]


@router.get("/reports")
def reports(
    q: str = Query("", max_length=80),
    day: date | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    w: str = Depends(worker),
):
    import re

    query = {"worker_id": w, "kind": "record_visit"}
    if q:
        query["household_name"] = {"$regex": re.escape(q), "$options": "i"}
    if day:
        query["visit_at"] = day_window(day)
    return [
        public(r)
        for r in db.records.find(query).sort("visit_at", -1).skip(offset).limit(limit)
    ]


@router.get("/reports/{identifier}")
def report(identifier: str, w: str = Depends(worker)):
    return public(scoped(db.records, w, identifier, kind="record_visit"))


@router.get("/reports/{identifier}/export/{format}")
def export_report(
    identifier: str, format: Literal["print", "csv"], w: str = Depends(worker)
):
    row = scoped(db.records, w, identifier, kind="record_visit")
    if format == "csv":
        return Response(
            spreadsheet(row),
            media_type="text/csv",
            headers={
                "Content-Disposition": 'attachment; filename="ashasathi-visit.csv"'
            },
        )
    return HTMLResponse(printable(row))


@router.post("/reports/{identifier}/translate", response_model=TranslationView)
def translation(identifier: str, req: LocaleIn, w: str = Depends(worker)):
    row = scoped(db.records, w, identifier, kind="record_visit")
    return {
        "locale": req.locale,
        "text": report_text(row, req.locale),
        "revision": row["revision"],
        "mode": row["mode"],
    }


@router.get("/followups")
def reminders(
    day: date | None = None,
    status: Literal["scheduled", "completed"] | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    w: str = Depends(worker),
):
    return followups(db, w, day, status, limit=limit, offset=offset)
