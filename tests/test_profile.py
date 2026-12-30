"""Tests for .claude/specs/04-profile-page-design.md."""

import re

from flask import render_template


def sign_in(client):
    return client.post(
        "/login", data={"email": "demo@spendly.com", "password": "demo123"}
    )


def profile_html(client):
    sign_in(client)
    response = client.get("/profile")
    assert response.status_code == 200
    return response.get_data(as_text=True)


def amounts(html):
    return [float(a.replace(",", "")) for a in re.findall(r"₹([\d,]+\.\d\d)", html)]


def test_signed_out_redirects_to_login(client):
    response = client.get("/profile")

    assert response.status_code == 302
    assert response.location == "/login"


def test_shows_all_four_sections(client):
    html = profile_html(client)

    for text in (
        "Demo User",
        "demo@spendly.com",
        "Member since December 2026",
        "Total spent",
        "Top category",
        "Recent transactions",
        "By category",
    ):
        assert text in html
    assert html.count('class="profile-badge"') == 8
    assert html.count("<progress") == 7
    assert "Sign out" in html


def test_figures_agree(client):
    total, *rest = amounts(profile_html(client))
    transactions, categories = rest[:8], rest[8:]

    assert total == sum(transactions) == sum(categories)
    assert categories == sorted(categories, reverse=True)


def test_no_inline_styles(client):
    html = profile_html(client)

    assert "style=" not in html
    assert "<style" not in html


def test_profile_is_not_cached(client):
    sign_in(client)

    assert client.get("/profile").headers["Cache-Control"] == "no-store"


def test_dates_are_readable(client):
    html = profile_html(client)

    assert "30 Dec 2026" in html
    assert 'datetime="2026-12-30"' in html


def test_empty_state(app):
    with app.test_request_context():
        html = render_template(
            "profile.html",
            user={"name": "New", "initials": "N", "email": "new@spendly.com",
                  "member_since": "December 2026"},
            stats={"total": 0, "count": 0, "top_category": None},
            transactions=[],
            categories=[],
        )

    assert "No transactions yet." in html
    assert "No spending to break down yet." in html
    assert "None yet" in html
    for absent in ("<table", "<progress", "/expenses/add"):
        assert absent not in html
