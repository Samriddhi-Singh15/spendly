"""Tests for .claude/specs/06-date-filter.md."""

import pytest

import database.db

DAYS = {"2026-01-10": "january", "2026-02-10": "february", "2026-03-10": "march"}


def add_row(user_id, date, description, amount=10):
    conn = database.db.get_db()
    with conn:
        conn.execute(
            "INSERT INTO expenses (user_id, amount, category, date, description)"
            " VALUES (?, ?, 'Food', ?, ?)",
            (user_id, amount, date, description),
        )
    conn.close()


@pytest.fixture
def signed_in(client):
    user = database.db.create_user("Filter", "filter@example.com", "password123")
    for date, description in DAYS.items():
        add_row(user, date, description)
    client.post("/login", data={"email": "filter@example.com", "password": "password123"})
    return client


def shown(html):
    return [name for name in DAYS.values() if f"<div>{name}</div>" in html]


@pytest.mark.parametrize(
    "query, expected",
    [
        ("", ["january", "february", "march"]),
        ("from=2026-02-10", ["february", "march"]),
        ("to=2026-02-10", ["january", "february"]),
        ("from=2026-02-10&to=2026-02-10", ["february"]),
        ("from=&to=", ["january", "february", "march"]),
    ],
)
def test_range_is_inclusive(signed_in, query, expected):
    html = signed_in.get(f"/profile?{query}").get_data(as_text=True)

    assert shown(html) == expected
    assert f"₹{10 * len(expected):,.2f}" in html
    assert f'<dd class="profile-value">{len(expected)}</dd>' in html


def test_form_keeps_dates_and_offers_clear(signed_in):
    html = signed_in.get("/profile?from=2026-02-01").get_data(as_text=True)

    assert 'name="from" value="2026-02-01"' in html
    assert ">Clear</a>" in html


def test_empty_range(signed_in):
    html = signed_in.get("/profile?from=2030-01-01").get_data(as_text=True)

    assert "No expenses in these dates." in html
    assert "₹0.00" in html


@pytest.mark.parametrize(
    "query, message",
    [
        ("from=yesterday", "Enter dates as YYYY-MM-DD."),
        ("to=2026-02-30", "Enter dates as YYYY-MM-DD."),
        ("from=20260210", "Enter dates as YYYY-MM-DD."),
        ("from=2026-03-01&to=2026-01-01", "The start date is after the end date."),
        ("from=%27+OR+1%3D1--", "Enter dates as YYYY-MM-DD."),
    ],
)
def test_bad_input_shows_error_and_everything(signed_in, query, message):
    response = signed_in.get(f"/profile?{query}")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert message in html
    assert shown(html) == list(DAYS.values())


def test_filter_never_shows_other_users(signed_in):
    html = signed_in.get("/profile?from=2000-01-01&to=2100-01-01").get_data(as_text=True)

    assert "Groceries" not in html
    assert html.count('class="profile-badge"') == 3
