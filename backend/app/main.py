from contextlib import asynccontextmanager
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from . import notebook_api, speech_api, turn_api
from .catalog import capabilities
from .config import uid
from .errors import Problem
from .storage import db, indexes


@asynccontextmanager
async def lifespan(app):
    indexes(db)
    yield


app = FastAPI(title="AshaSathi", version="1.0", lifespan=lifespan)
PREFIX = "/api/v1"
for router in (notebook_api.router, turn_api.router, speech_api.router):
    app.include_router(router, prefix=PREFIX)


def failure(request, status, code, message):
    return JSONResponse(
        status_code=status,
        content={
            "code": code,
            "message": message,
            "request_id": request.state.request_id,
        },
    )


@app.middleware("http")
async def boundary(request: Request, call_next):
    request.state.request_id = uid()
    origin = request.headers.get("origin")
    if (
        request.method != "GET"
        and origin
        and urlsplit(origin).netloc != request.headers.get("host")
    ):
        return failure(request, 403, "ORIGIN_DENIED", "Open the notebook directly.")
    response = await call_next(request)
    response.headers.update(
        {"X-Request-ID": request.state.request_id, "Cache-Control": "no-store"}
    )
    return response


@app.exception_handler(Problem)
async def problem(request, exc):
    return failure(request, exc.status, exc.code, exc.message)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return failure(
        request,
        422,
        "INVALID_INPUT",
        "Please check the language, text and draft version.",
    )


@app.exception_handler(PyMongoError)
async def database_error(request, exc):
    return failure(
        request,
        503,
        "DATABASE_UNAVAILABLE",
        "Notebook storage is unavailable. Reconnect and retry.",
    )


@app.get(PREFIX + "/health")
def health():
    return {"service": "AshaSathi", "version": "1.0", "status": "alive"}


@app.get(PREFIX + "/ready")
def ready():
    db.command("ping")
    return {"database": "ready", "live_provider_configured": capabilities()["live"]}


@app.get(PREFIX + "/capabilities")
def info():
    return capabilities()
