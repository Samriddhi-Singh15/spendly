"""Tests for the landing page's sample card and account buttons."""


def test_sample_card_shows_remaining_budget(client):
    assert b"27% remaining" in client.get("/").data


def test_signed_out_visitor_is_offered_an_account(client):
    html = client.get("/").get_data(as_text=True)

    assert html.count(">Create free account</a>") == 2
    assert "Go to my profile" not in html


def test_signed_in_user_is_sent_to_their_profile(client, new_user):
    html = client.get("/").get_data(as_text=True)

    assert html.count(">Go to my profile</a>") == 2
    assert html.count('href="/profile"') == 2
    assert "Create free account" not in html
