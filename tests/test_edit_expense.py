"""Tests for .claude/specs/08-edit-expense.md."""

import pytest

import database.db

CHANGED = {
    "amount": "99.50",
    "category": "Bills",
    "date": "2026-05-06",
    "description": "Water bill",
}


@pytest.fixture
def mine(new_user):
    return database.db.create_expense(new_user, 40, "Food", "2026-01-02", "Tea")


@pytest.fixture
def theirs(app):
    other = database.db.create_user("Other", "other@example.com", "password123")
    expense_id = database.db.create_expense(other, 70, "Health", "2026-01-03", "Secret")
    return other, expense_id


def test_signed_out_redirects_to_login(client):
    assert client.get("/expenses/1/edit").location == "/login"
    assert client.post("/expenses/1/edit", data=CHANGED).location == "/login"


def test_form_is_prefilled(client, mine):
    response = client.get(f"/expenses/{mine}/edit")
    html = response.get_data(as_text=True)

    assert response.headers["Cache-Control"] == "no-store"
    for text in ('value="40.00"', '<option value="Food" selected>',
                 'value="2026-01-02"', 'value="Tea"'):
        assert text in html


def test_profile_links_to_edit(client, mine):
    assert f'href="/expenses/{mine}/edit"'.encode() in client.get("/profile").data


def test_saves_changes(client, new_user, mine, csrf):
    response = client.post(f"/expenses/{mine}/edit",
                           data={**CHANGED, "csrf_token": csrf})

    assert response.location == "/profile"
    assert dict(database.db.get_expense(mine, new_user)) == {
        **CHANGED, "id": mine, "amount": 99.5}
    assert b"Expense updated." in client.get("/profile").data


@pytest.mark.parametrize("change", [{"amount": "-1"}, {"category": "Nope"}])
def test_invalid_input_changes_nothing(client, new_user, mine, csrf, change):
    response = client.post(f"/expenses/{mine}/edit",
                           data={**CHANGED, **change, "csrf_token": csrf})

    assert response.status_code == 400
    assert b'value="Water bill"' in response.data
    assert database.db.get_expense(mine, new_user)["description"] == "Tea"


def test_post_needs_csrf_token(client, new_user, mine):
    assert client.post(f"/expenses/{mine}/edit", data=CHANGED).status_code == 400
    assert database.db.get_expense(mine, new_user)["description"] == "Tea"


def test_cannot_see_or_change_another_users_expense(client, csrf, theirs):
    other, expense_id = theirs
    url = f"/expenses/{expense_id}/edit"

    page = client.get(url)
    assert page.status_code == 404
    assert b"Secret" not in page.data
    assert client.post(url, data={**CHANGED, "csrf_token": csrf}).status_code == 404
    assert database.db.get_expense(expense_id, other)["description"] == "Secret"


@pytest.mark.parametrize("expense_id", ["9999", "99999999999999999999"])
def test_unknown_id_is_404(client, new_user, expense_id):
    assert client.get(f"/expenses/{expense_id}/edit").status_code == 404
