import os
from uuid import uuid4

os.environ["MONGO_DB"] = "asha_test_" + uuid4().hex
os.environ["SARVAM_API_KEY"] = ""
os.environ["GEMINI_API_KEY"] = ""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import db


@pytest.fixture(scope="session", autouse=True)
def cleanup():
    yield
    assert db.name.startswith("asha_test_")
    db.client.drop_database(db.name)


@pytest.fixture
def api():
    with TestClient(app, base_url="http://notebook") as client:
        assert client.post("/api/v1/demo/session").status_code == 201
        yield client
