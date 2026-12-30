import datetime
import functools
import os
import re
import secrets

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from database.db import (
    CATEGORIES,
    create_expense,
    create_user,
    delete_expense as delete_expense_row,
    get_category_totals,
    get_expense,
    get_expenses,
    get_user_by_email,
    get_user_by_id,
    init_db,
    seed_db,
    update_expense,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

MAX_AMOUNT = 10_000_000
MAX_DESCRIPTION = 200
# The largest id SQLite can hold; anything longer is a plain 404.
EXPENSE_ID = "<int(max=9223372036854775807):expense_id>"

with app.app_context():
    init_db()
    seed_db()


@app.after_request
def no_store_auth_pages(response):
    # Stop the Back button showing a saved form or profile page.
    if request.endpoint in ("login", "register", "profile", "add_expense", "edit_expense"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.template_filter("display_date")
def display_date(value):
    """Turn an ISO date such as 2026-12-30 into 30 Dec 2026."""
    day = datetime.date.fromisoformat(value)
    return f"{day.day} {day:%b %Y}"


# ------------------------------------------------------------------ #
# Helpers                                                             #
# ------------------------------------------------------------------ #

def login_required(view):
    """Send signed-out visitors to sign in, and load the user into g.user."""

    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        user_id = session.get("user_id")
        g.user = get_user_by_id(user_id) if user_id else None
        if g.user is None:
            session.clear()
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def csrf_token():
    """Return this session's CSRF token, creating it on first use."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = csrf_token


def check_csrf():
    expected = session.get("csrf_token", "")
    sent = request.form.get("csrf_token", "")
    if not expected or not secrets.compare_digest(sent.encode(), expected.encode()):
        abort(400)


def read_expense_form(form):
    """Return (values, error) for a submitted expense form.

    values holds what to save, or what was typed if there is an error.
    """
    values = {
        key: form.get(key, "").strip()
        for key in ("amount", "category", "date", "description")
    }
    amount = values["amount"]

    if not all((amount, values["category"], values["date"])):
        error = "Amount, category and date are required."
    elif not re.fullmatch(r"\d+(\.\d{0,2})?|\.\d{1,2}", amount, re.ASCII):
        error = "Enter the amount as a number with up to 2 decimals."
    elif not 0 < float(amount) <= MAX_AMOUNT:
        error = f"Amount must be more than 0 and at most {MAX_AMOUNT:,}."
    elif values["category"] not in CATEGORIES:
        error = "Choose a category from the list."
    elif parse_date(values["date"]) is None:
        error = "Enter a valid date."
    elif len(values["description"]) > MAX_DESCRIPTION:
        error = f"Description must be at most {MAX_DESCRIPTION} characters."
    else:
        values["amount"] = float(amount)
        return values, None
    return values, error


def expense_page(title, submit_label, values, error=None):
    page = render_template(
        "expense_form.html",
        title=title,
        submit_label=submit_label,
        values=values,
        error=error,
        categories=CATEGORIES,
        max_description=MAX_DESCRIPTION,
    )
    return page, 400 if error else 200


def profile_header(user):
    joined = datetime.datetime.fromisoformat(user["created_at"])
    return {
        "name": user["name"],
        "initials": "".join(word[0] for word in user["name"].split()[:2]).upper(),
        "email": user["email"],
        "member_since": f"{joined:%B %Y}",
    }


def parse_date(value):
    """Return the date for a YYYY-MM-DD string, or None if it isn't one."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value, re.ASCII):
        return None
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        return None


def date_range(args):
    """Read ?from= and ?to= and return (start, end, error).

    start and end are ISO strings or None. Both are None after an error.
    """
    values = [args.get(key, "").strip() for key in ("from", "to")]
    if any(value and parse_date(value) is None for value in values):
        return None, None, "Enter dates as YYYY-MM-DD."

    start, end = (value or None for value in values)
    if start and end and start > end:
        return None, None, "The start date is after the end date."
    return start, end, None


def summarise(categories):
    """Headline figures from category totals ordered largest first."""
    return {
        "total": sum(row["amount"] for row in categories),
        "count": sum(row["count"] for row in categories),
        "top_category": categories[0]["name"] if categories else None,
    }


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
@login_required
def profile():
    start, end, error = date_range(request.args)
    categories = get_category_totals(g.user["id"], start, end)

    return render_template(
        "profile.html",
        user=profile_header(g.user),
        stats=summarise(categories),
        transactions=get_expenses(g.user["id"], start, end),
        categories=categories,
        filters=request.args,
        filtered=bool(start or end),
        error=error,
    )


@app.route("/expenses/add", methods=["GET", "POST"])
@login_required
def add_expense():
    values, error = {"date": datetime.date.today().isoformat()}, None

    if request.method == "POST":
        check_csrf()
        values, error = read_expense_form(request.form)
        if not error:
            create_expense(g.user["id"], **values)
            flash("Expense added.", "success")
            return redirect(url_for("profile"))

    return expense_page("Add expense", "Save expense", values, error)


@app.route(f"/expenses/{EXPENSE_ID}/edit", methods=["GET", "POST"])
@login_required
def edit_expense(expense_id):
    expense = get_expense(expense_id, g.user["id"])
    if expense is None:
        abort(404)

    values, error = dict(expense), None
    values["amount"] = f"{expense['amount']:.2f}"
    values["description"] = expense["description"] or ""

    if request.method == "POST":
        check_csrf()
        values, error = read_expense_form(request.form)
        if not error:
            if not update_expense(expense_id, g.user["id"], **values):
                abort(404)
            flash("Expense updated.", "success")
            return redirect(url_for("profile"))

    return expense_page("Edit expense", "Save changes", values, error)


@app.route(f"/expenses/{EXPENSE_ID}/delete", methods=["POST"])
@login_required
def delete_expense(expense_id):
    check_csrf()
    if not delete_expense_row(expense_id, g.user["id"]):
        abort(404)
    flash("Expense deleted.", "success")
    return redirect(url_for("profile"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
