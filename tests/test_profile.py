"""Tests for .claude/specs/04-profile-page-design.md and 05-profile-backend.md."""

import re

import database.db


def sign_in(client, email="demo@spendly.com", password="demo123"):
    return client.post("/login", data={"email": email, "password": password})


def profile_html(client, **credentials):
    sign_in(client, **credentials)
    response = client.get("/profile")
    assert response.status_code == 200
    return response.get_data(as_text=True)


def amounts(html):
    """The amounts shown on the page, leaving out the delete prompts."""
    html = re.sub(r'data-confirm="[^"]*"', "", html)
    return [float(a.replace(",", "")) for a in re.findall(r"₹([\d,]+\.\d\d)", html)]


def add_row(user_id, amount, category, date, description):
    conn = database.db.get_db()
    with conn:
        conn.execute(
            "INSERT INTO expenses (user_id, amount, category, date, description)"
            " VALUES (?, ?, ?, ?, ?)",
            (user_id, amount, category, date, description),
        )
    conn.close()


def test_signed_out_redirects_to_login(client):
    response = client.get("/profile")

    assert response.status_code == 302
    assert response.location == "/login"


def test_shows_all_four_sections(client):
    html = profile_html(client)

    for text in (
        "Demo User",
        "demo@spendly.com",
        "Member since",
        "Total spent",
        "Top category",
        "Recent transactions",
        "By category",
        "Sign out",
    ):
        assert text in html
    assert html.count('class="profile-badge"') == 8
    assert html.count("<progress") == 7


def test_figures_agree(client):
    total, *rest = amounts(profile_html(client))
    transactions, categories = rest[:8], rest[8:]

    assert total == 5799.00 == sum(transactions) == sum(categories)
    assert categories == sorted(categories, reverse=True)


def test_shows_only_the_signed_in_users_data(client):
    other = database.db.create_user("Asha Rao", "asha@example.com", "password123")
    add_row(other, 75.5, "Food", "2026-03-04", "Asha's samosa")

    mine = profile_html(client, email="asha@example.com", password="password123")

    assert "Asha Rao" in mine and "asha@example.com" in mine
    assert ">AR<" in mine
    assert "4 Mar 2026" in mine and 'datetime="2026-03-04"' in mine
    assert amounts(mine) == [75.5, 75.5, 75.5]
    assert "Groceries" not in mine

    client.get("/logout")
    assert "samosa" not in profile_html(client)


def test_new_account_sees_empty_state(client):
    database.db.create_user("New", "new@example.com", "password123")

    html = profile_html(client, email="new@example.com", password="password123")

    assert "No transactions yet." in html
    assert "No spending to break down yet." in html
    assert "None yet" in html
    assert amounts(html) == [0.0]
    assert "<table" not in html and "<progress" not in html


def test_missing_description_shows_category(client):
    user = database.db.create_user("New", "new@example.com", "password123")
    add_row(user, 10, "Health", "2026-01-01", None)

    html = profile_html(client, email="new@example.com", password="password123")

    assert "<div>Health</div>" in html
    assert "None" not in html


def test_session_for_missing_user_is_cleared(client):
    with client.session_transaction() as session:
        session["user_id"] = 999

    response = client.get("/profile")

    assert response.location == "/login"
    with client.session_transaction() as session:
        assert "user_id" not in session


def test_no_inline_styles(client):
    html = profile_html(client)

    assert "style=" not in html
    assert "<style" not in html


def test_profile_is_not_cached(client):
    sign_in(client)

    assert client.get("/profile").headers["Cache-Control"] == "no-store"
