import datetime
import os
import re
import secrets

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from database.db import create_user, get_db, get_user_by_email, init_db, seed_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

with app.app_context():
    init_db()
    seed_db()


@app.after_request
def no_store_auth_pages(response):
    # Stop the Back button showing a saved form or profile page.
    if request.endpoint in ("login", "register", "profile"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.template_filter("display_date")
def display_date(value):
    """Turn an ISO date such as 2026-12-30 into 30 Dec 2026."""
    day = datetime.date.fromisoformat(value)
    return f"{day.day} {day:%b %Y}"


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("profile"))

    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    status = 400
    if not all((name, email, password, confirm_password)):
        error = "All fields are required."
    elif not re.fullmatch(r"[^@\s]+@[^@\s]+", email):
        error = "Enter a valid email address."
    elif len(password) < 8:
        error = "Password must be at least 8 characters."
    elif password != confirm_password:
        error = "Passwords do not match."
    elif create_user(name, email, password) is None:
        error = "An account with that email already exists."
        status = 409
    else:
        return redirect(url_for("login", registered=1))

    return (
        render_template("register.html", error=error, name=name, email=email),
        status,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if session.get("user_id"):
            return redirect(url_for("profile"))
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        error, status = "All fields are required.", 400
    else:
        user = get_user_by_email(email)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash(f"Welcome back, {user['name']}!", "welcome")
            return redirect(url_for("profile"))
        error, status = "Invalid email or password.", 401

    return render_template("login.html", error=error, email=email), status


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    # Sample data until Step 5 reads it from the database.
    user = {
        "name": "Demo User",
        "initials": "DU",
        "email": "demo@spendly.com",
        "member_since": "December 2026",
    }
    stats = {"total": 5799.00, "count": 8, "top_category": "Bills"}
    transactions = [
        {"date": date, "description": description,
         "category": category, "amount": amount}
        for date, description, category, amount in (
            ("2026-12-30", "Groceries", "Food", 980.00),
            ("2026-12-25", "Miscellaneous", "Other", 150.00),
            ("2026-12-21", "Clothes", "Shopping", 1299.00),
            ("2026-12-17", "Movie tickets", "Entertainment", 350.00),
            ("2026-12-13", "Pharmacy", "Health", 420.00),
            ("2026-12-09", "Electricity bill", "Bills", 1850.00),
            ("2026-12-05", "Metro card top-up", "Transport", 500.00),
            ("2026-12-01", "Lunch", "Food", 250.00),
        )
    ]
    categories = [
        {"name": "Bills", "amount": 1850.00},
        {"name": "Shopping", "amount": 1299.00},
        {"name": "Food", "amount": 1230.00},
        {"name": "Transport", "amount": 500.00},
        {"name": "Health", "amount": 420.00},
        {"name": "Entertainment", "amount": 350.00},
        {"name": "Other", "amount": 150.00},
    ]

    return render_template(
        "profile.html",
        user=user,
        stats=stats,
        transactions=transactions,
        categories=categories,
    )


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
