"""Tests for .claude/specs/04-profile-page-design.md."""

import re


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
