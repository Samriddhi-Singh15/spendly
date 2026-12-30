"""Tests for .claude/specs/07-add-expense.md."""

import datetime

import pytest

import database.db

VALID = {
    "amount": "123.45",
    "category": "Food",
    "date": "2026-03-04",
    "description": "Dinner",
}


def rows(user_id):
    return [dict(row) for row in database.db.get_expenses(user_id)]


@pytest.mark.parametrize("method", ["get", "post"])
def test_signed_out_redirects_to_login(client, method):
    response = getattr(client, method)("/expenses/add")

    assert response.location == "/login"


def test_form_defaults_to_today(client, new_user):
    response = client.get("/expenses/add")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
    assert f'value="{datetime.date.today().isoformat()}"' in html
    for category in database.db.CATEGORIES:
        assert f'<option value="{category}"' in html


def test_adds_expense_for_signed_in_user(client, new_user, csrf):
    data = {**VALID, "csrf_token": csrf, "user_id": "1"}

    response = client.post("/expenses/add", data=data)

    assert response.location == "/profile"
    [row] = rows(new_user)
    assert {key: row[key] for key in VALID} == {**VALID, "amount": 123.45}
    page = client.get("/profile").get_data(as_text=True)
    assert "Expense added." in page and "Dinner" in page and "₹123.45" in page


def test_description_is_optional_and_escaped(client, new_user, csrf):
    client.post("/expenses/add", data={**VALID, "csrf_token": csrf, "description": ""})
    client.post("/expenses/add",
                data={**VALID, "csrf_token": csrf, "description": "<script>x</script>"})

    assert len(rows(new_user)) == 2
    assert b"<script>x" not in client.get("/profile").data


@pytest.mark.parametrize(
    "field, value",
    [
        ("amount", ""), ("amount", "0"), ("amount", "-5"), ("amount", "nan"),
        ("amount", "inf"), ("amount", "1e3"), ("amount", "1.234"),
        ("amount", "10000001"), ("category", ""), ("category", "Gambling"),
        ("date", ""), ("date", "2026-02-30"), ("date", "04/03/2026"),
        ("description", "x" * 201),
    ],
)
def test_invalid_input_saves_nothing(client, new_user, csrf, field, value):
    response = client.post("/expenses/add",
                           data={**VALID, "csrf_token": csrf, field: value})

    assert response.status_code == 400
    assert b'class="auth-error"' in response.data
    assert rows(new_user) == []


@pytest.mark.parametrize("token", [None, "", "wrong", "é"])
def test_post_needs_csrf_token(client, new_user, csrf, token):
    data = VALID if token is None else {**VALID, "csrf_token": token}

    assert client.post("/expenses/add", data=data).status_code == 400
    assert rows(new_user) == []
