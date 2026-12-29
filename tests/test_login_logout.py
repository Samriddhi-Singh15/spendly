"""Tests for .claude/specs/03-login-logout.md.

Every test runs against a temporary database. The tracked spendly.db must not
change.
"""

import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import database.db  # noqa: E402

REAL_DB_PATH = database.db.DB_PATH

DEMO_EMAIL = "demo@spendly.com"
DEMO_PASSWORD = "demo123"
INVALID = b"Invalid email or password."
REQUIRED = b"All fields are required."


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


def sign_in(client, email=DEMO_EMAIL, password=DEMO_PASSWORD):
    return client.post("/login", data={"email": email, "password": password})


def register_data(email="new@example.com"):
    return {
        "name": "New Person",
        "email": email,
        "password": "password123",
        "confirm_password": "password123",
    }


def session_data(client):
    with client.session_transaction() as session:
        return dict(session)


def test_demo_sign_in_shows_name_and_welcome_once(client):
    response = sign_in(client)

    assert response.status_code == 302
    assert response.location == "/"

    first = client.get("/")
    assert first.data.count(b"Welcome back, Demo User!") == 1
    assert (
        b'<div class="auth-success" role="status">Welcome back, Demo User!</div>'
        in first.data
    )

    # Check the navbar once the message, which also holds the name, has gone.
    second = client.get("/")
    assert b"Welcome back" not in second.data
    assert b'<span class="nav-user">Demo User</span>' in second.data
    assert b"Sign out" in second.data


def test_session_holds_only_user_id_and_name(client):
    with client.session_transaction() as session:
        session["leftover"] = "old"

    sign_in(client)
    client.get("/")  # consume the flashed welcome message

    user = database.db.get_user_by_email(DEMO_EMAIL)
    assert session_data(client) == {"user_id": user["id"], "user_name": "Demo User"}


def test_new_account_can_sign_in(client):
    response = client.post("/register", data=register_data())

    assert b"Account created. Please sign in." in client.get(response.location).data
    assert sign_in(client, "new@example.com", "password123").status_code == 302
    assert session_data(client)["user_name"] == "New Person"


def test_email_ignores_case_and_surrounding_spaces(client):
    response = sign_in(client, "  DEMO@Spendly.COM  ")

    assert response.status_code == 302
    assert "user_id" in session_data(client)


@pytest.mark.parametrize(
    "email, password",
    [
        (DEMO_EMAIL, "wrong-password"),
        ("nobody@example.com", DEMO_PASSWORD),
        (DEMO_EMAIL, f" {DEMO_PASSWORD} "),  # passwords are not trimmed
    ],
)
def test_bad_credentials_are_rejected(client, email, password):
    response = sign_in(client, email, password)

    assert response.status_code == 401
    assert INVALID in response.data
    assert "user_id" not in session_data(client)


@pytest.mark.parametrize(
    "data",
    [
        {"email": "", "password": DEMO_PASSWORD},
        {"email": "   ", "password": DEMO_PASSWORD},
        {"email": DEMO_EMAIL, "password": ""},
        {"email": DEMO_EMAIL},
        {"password": DEMO_PASSWORD},
        {},
    ],
)
def test_empty_or_missing_fields_are_rejected(client, data):
    response = client.post("/login", data=data)

    assert response.status_code == 400
    assert REQUIRED in response.data
    assert "user_id" not in session_data(client)


def test_error_keeps_email_but_not_password(client):
    response = sign_in(client, " Someone@Example.com ", "secret-attempt")

    assert b'value="someone@example.com"' in response.data
    assert b"secret-attempt" not in response.data


def test_signed_in_state_persists_across_pages(client):
    sign_in(client)

    for path in ("/", "/terms", "/privacy", "/"):
        assert b"Sign out" in client.get(path).data


@pytest.mark.parametrize("path", ["/login", "/register"])
def test_signed_in_user_is_redirected_from_auth_pages(client, path):
    sign_in(client)

    response = client.get(path)

    assert response.status_code == 302
    assert response.location == "/"


def test_signed_in_user_cannot_register_another_account(client):
    sign_in(client)

    response = client.post("/register", data=register_data())

    assert response.status_code == 302
    assert response.location == "/"
    assert database.db.get_user_by_email("new@example.com") is None


def test_sign_out_clears_session(client):
    sign_in(client)

    response = client.get("/logout")

    assert response.status_code == 302
    assert response.location == "/"
    assert session_data(client) == {}

    page = client.get("/")
    assert b"Sign in" in page.data
    assert b"Get started" in page.data
    assert b"Sign out" not in page.data


def test_logout_while_signed_out_redirects(client):
    response = client.get("/logout")

    assert response.status_code == 302
    assert response.location == "/"


@pytest.mark.parametrize("path", ["/", "/login", "/register", "/terms", "/privacy"])
def test_pages_load_when_signed_out(client, path):
    assert client.get(path).status_code == 200


@pytest.mark.parametrize("path", ["/login", "/register"])
def test_auth_pages_are_not_cached(client, path):
    assert client.get(path).headers["Cache-Control"] == "no-store"
