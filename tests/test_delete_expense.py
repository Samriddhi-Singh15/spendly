"""Tests for .claude/specs/09-delete-expense.md."""

import pytest

import database.db


@pytest.fixture
def mine(new_user):
    return database.db.create_expense(new_user, 40, "Food", "2026-01-02", "Tea")


def ids(user_id):
    return [row["id"] for row in database.db.get_expenses(user_id)]


def test_signed_out_redirects_to_login(client):
    assert client.post("/expenses/1/delete").location == "/login"


def test_profile_has_confirmed_post_form(client, mine):
    html = client.get("/profile").get_data(as_text=True)

    assert f'method="post" action="/expenses/{mine}/delete"' in html
    assert 'data-confirm="Delete Tea (₹40.00)? This cannot be undone."' in html
    assert b"window.confirm" in client.get("/static/js/main.js").data


def test_deletes_only_that_expense(client, new_user, mine, csrf):
    keep = database.db.create_expense(new_user, 5, "Food", "2026-01-02", "Bun")

    response = client.post(f"/expenses/{mine}/delete", data={"csrf_token": csrf})

    assert response.location == "/profile"
    assert ids(new_user) == [keep]
    assert b"Expense deleted." in client.get("/profile").data


def test_get_does_not_delete(client, new_user, mine):
    assert client.get(f"/expenses/{mine}/delete").status_code == 405
    assert ids(new_user) == [mine]


def test_post_needs_csrf_token(client, new_user, mine):
    assert client.post(f"/expenses/{mine}/delete").status_code == 400
    assert ids(new_user) == [mine]


def test_cannot_delete_another_users_expense(client, new_user, csrf):
    other = database.db.create_user("Other", "other@example.com", "password123")
    theirs = database.db.create_expense(other, 70, "Health", "2026-01-03", "Secret")

    response = client.post(f"/expenses/{theirs}/delete", data={"csrf_token": csrf})

    assert response.status_code == 404
    assert ids(other) == [theirs]


@pytest.mark.parametrize("expense_id", ["9999", "99999999999999999999"])
def test_unknown_id_is_404(client, csrf, expense_id):
    response = client.post(f"/expenses/{expense_id}/delete",
                           data={"csrf_token": csrf})

    assert response.status_code == 404
