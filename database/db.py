import sqlite3
from datetime import date
from pathlib import Path

from werkzeug.security import generate_password_hash

DB_PATH = Path(__file__).resolve().parent.parent / "spendly.db"

CATEGORIES = (
    "Food",
    "Transport",
    "Bills",
    "Health",
    "Entertainment",
    "Shopping",
    "Other",
)


def get_db():
    """Return a new connection. The caller is responsible for closing it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create the tables if they don't exist."""
    conn = get_db()
    try:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    name          TEXT NOT NULL,
                    email         TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at    TEXT DEFAULT (datetime('now'))
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id     INTEGER NOT NULL REFERENCES users (id),
                    amount      REAL NOT NULL,
                    category    TEXT NOT NULL,
                    date        TEXT NOT NULL,
                    description TEXT,
                    created_at  TEXT DEFAULT (datetime('now'))
                )
            """)
    finally:
        conn.close()


def create_user(name, email, password):
    """Insert a user and return the new id, or None if the email is taken.

    The email must already be normalised: UNIQUE is case-sensitive.
    """
    password_hash = generate_password_hash(password)

    conn = get_db()
    try:
        with conn:
            return conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, password_hash),
            ).lastrowid
    except sqlite3.IntegrityError as error:
        if "users.email" in str(error):
            return None
        raise
    finally:
        conn.close()


def get_user_by_email(email):
    """Return the user row for this email, or None.

    The email must already be lowercased.
    """
    conn = get_db()
    try:
        return conn.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    finally:
        conn.close()


def get_user_by_id(user_id):
    """Return the user row for this id, or None."""
    conn = get_db()
    try:
        return conn.execute(
            "SELECT id, name, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    finally:
        conn.close()


def get_expenses(user_id, start=None, end=None):
    """Return this user's expenses, newest first.

    start and end are optional ISO dates, both inclusive.
    """
    conn = get_db()
    try:
        return conn.execute(
            "SELECT id, amount, category, date, description FROM expenses"
            " WHERE user_id = ?"
            " AND (? IS NULL OR date >= ?) AND (? IS NULL OR date <= ?)"
            " ORDER BY date DESC, id DESC",
            (user_id, start, start, end, end),
        ).fetchall()
    finally:
        conn.close()


def get_category_totals(user_id, start=None, end=None):
    """Return this user's spending per category, largest first."""
    conn = get_db()
    try:
        return conn.execute(
            "SELECT category AS name, ROUND(SUM(amount), 2) AS amount,"
            " COUNT(*) AS count FROM expenses WHERE user_id = ?"
            " AND (? IS NULL OR date >= ?) AND (? IS NULL OR date <= ?)"
            " GROUP BY category ORDER BY amount DESC, name",
            (user_id, start, start, end, end),
        ).fetchall()
    finally:
        conn.close()


def create_expense(user_id, amount, category, date, description):
    """Insert an expense for this user and return its id."""
    conn = get_db()
    try:
        with conn:
            return conn.execute(
                "INSERT INTO expenses (user_id, amount, category, date, description)"
                " VALUES (?, ?, ?, ?, ?)",
                (user_id, amount, category, date, description),
            ).lastrowid
    finally:
        conn.close()


def get_expense(expense_id, user_id):
    """Return the expense if this user owns it, otherwise None."""
    conn = get_db()
    try:
        return conn.execute(
            "SELECT id, amount, category, date, description FROM expenses"
            " WHERE id = ? AND user_id = ?",
            (expense_id, user_id),
        ).fetchone()
    finally:
        conn.close()


def update_expense(expense_id, user_id, amount, category, date, description):
    """Update this user's expense. Return False if they have no such expense."""
    conn = get_db()
    try:
        with conn:
            return conn.execute(
                "UPDATE expenses SET amount = ?, category = ?, date = ?,"
                " description = ? WHERE id = ? AND user_id = ?",
                (amount, category, date, description, expense_id, user_id),
            ).rowcount == 1
    finally:
        conn.close()


def delete_expense(expense_id, user_id):
    """Delete this user's expense. Return False if they have no such expense."""
    conn = get_db()
    try:
        with conn:
            return conn.execute(
                "DELETE FROM expenses WHERE id = ? AND user_id = ?",
                (expense_id, user_id),
            ).rowcount == 1
    finally:
        conn.close()


def seed_db():
    """Insert a demo user and sample expenses, only if there are no users."""
    samples = [
        (250.0, "Food", "Lunch"),
        (500.0, "Transport", "Metro card top-up"),
        (1850.0, "Bills", "Electricity bill"),
        (420.0, "Health", "Pharmacy"),
        (350.0, "Entertainment", "Movie tickets"),
        (1299.0, "Shopping", "Clothes"),
        (150.0, "Other", "Miscellaneous"),
        (980.0, "Food", "Groceries"),
    ]

    conn = get_db()
    try:
        with conn:
            # Lock before checking, so two processes can't both seed.
            conn.execute("BEGIN IMMEDIATE")
            if conn.execute("SELECT 1 FROM users LIMIT 1").fetchone():
                return

            user_id = conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("Demo User", "demo@spendly.com", generate_password_hash("demo123")),
            ).lastrowid

            # Spread the dates from the 1st of this month up to today.
            today = date.today()
            expenses = []
            for i, (amount, category, description) in enumerate(samples):
                day = 1 + i * (today.day - 1) // (len(samples) - 1)
                expense_date = today.replace(day=day).isoformat()
                expenses.append(
                    (user_id, amount, category, expense_date, description)
                )

            conn.executemany(
                "INSERT INTO expenses (user_id, amount, category, date, description)"
                " VALUES (?, ?, ?, ?, ?)",
                expenses,
            )
    finally:
        conn.close()
