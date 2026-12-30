"""Shared fixtures: every test runs against a temporary database."""

import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import database.db  # noqa: E402

REAL_DB_PATH = database.db.DB_PATH


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


@pytest.fixture(scope="session", autouse=True)
def real_db_untouched():
    before = _digest(REAL_DB_PATH)
    yield
    assert _digest(REAL_DB_PATH) == before


@pytest.fixture
def app(tmp_path, monkeypatch):
    # Redirect before importing: app.py creates and seeds the database on import.
    monkeypatch.setattr(database.db, "DB_PATH", tmp_path / "test.db")
    from app import app as flask_app

    # The import is cached, so each new database needs setting up here.
    database.db.init_db()
    database.db.seed_db()
    monkeypatch.setitem(flask_app.config, "TESTING", True)
    return flask_app


@pytest.fixture
def new_user(client):
    """Create a user, sign them in and return their id."""
    user_id = database.db.create_user("Owner", "owner@example.com", "password123")
    client.post("/login", data={"email": "owner@example.com", "password": "password123"})
    return user_id


@pytest.fixture
def csrf(client, new_user):
    """The signed-in user's CSRF token, as a form would carry it."""
    client.get("/expenses/add")
    with client.session_transaction() as session:
        return session["csrf_token"]
