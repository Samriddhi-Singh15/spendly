CLAUDE.md
Project overview
Spendly is a lightweight personal expense tracker built with Flask and SQLite.

Architecture
spendly/
├── app.py              # All routes — single file, no blueprints
├── database/
│   └── db.py           # Schema, seed data, CATEGORIES and all queries
├── templates/
│   ├── base.html       # Shared layout — all templates must extend this
│   └── *.html          # One template per page
├── static/
│   ├── css/
│   │   ├── style.css       # Global styles
│   │   ├── landing.css     # Landing-page-only styles
│   │   ├── profile.css     # Profile-page styles
│   │   └── expense.css     # Add/edit form styles
│   └── js/
│       └── main.js         # Vanilla JS only (confirm prompt for data-confirm forms)
├── tests/              # pytest tests
└── requirements.txt
Where things belong:

New routes → app.py only, no blueprints
DB logic → database/db.py only, never inline in routes
New pages → new .html file extending base.html
Page-specific styles → new .css file, not inline <style> tags
Code style
Python: PEP 8, snake_case for all variables and functions
Templates: Jinja2 with url_for() for every internal link — never hardcode URLs
Route functions: one responsibility only — fetch data, render template, done
DB queries: always use parameterized queries (? placeholders) — never f-strings in SQL
Error handling: use abort() for HTTP errors, not bare return "error string"
Tech constraints
Flask only — no FastAPI, no Django, no other web frameworks
SQLite only — no PostgreSQL, no SQLAlchemy ORM, no external DB
Vanilla JS only — no React, no jQuery, no npm packages
No new pip packages — work within requirements.txt as-is unless explicitly told otherwise
Python 3.10+ assumed — f-strings and match statements are fine
Subagent Policy
Always use a builtin explore subagent for codebase exploration before implementing any new feature
Always use a subagent to verify test results after any implementation
When asked to plan, delegate codebase research to a subagent before presenting the plan
always use a builtin plan subagent in plan mode
Commands
# Setup
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run dev server (port 5001)
python app.py

# Run all tests
pytest

# Run a specific test file
pytest tests/test_foo.py

# Run a specific test by name
pytest -k "test_name"

# Run tests with output visible
pytest -s
Implemented vs stub routes
Route	Status
GET /	Implemented — renders landing.html
GET, POST /register	Implemented — renders register.html, creates the account
GET, POST /login	Implemented — renders login.html, signs the user in
GET /logout	Implemented — clears the session, redirects to /
GET /terms	Implemented — renders terms.html
GET /privacy	Implemented — renders privacy.html
GET /profile	Implemented — the signed-in user's details and expenses, filtered by ?from=&to=
GET, POST /expenses/add	Implemented — renders expense_form.html, saves the expense
GET, POST /expenses/<id>/edit	Implemented — renders expense_form.html pre-filled, saves changes
POST /expenses/<id>/delete	Implemented — POST only, deletes the expense
Steps 1–9 are complete; specs are in .claude/specs/.

Warnings and things to avoid
Never return raw strings from routes — render a template or redirect
Never hardcode URLs in templates — always use url_for()
Never put DB logic in route functions — it belongs in database/db.py
Never install new packages mid-feature without flagging it — keep requirements.txt in sync
Never use JS frameworks — the frontend is intentionally vanilla
Every expense query must filter by user_id; another user's expense is a 404
Every signed-in route uses @login_required; every expense POST calls check_csrf() and its form sends csrf_token
Tests must use the temporary database from tests/conftest.py; never commit .db files
FK enforcement is manual — SQLite foreign keys are off by default; get_db() must run PRAGMA foreign_keys = ON on every connection
The app runs on port 5001, not the Flask default 5000 — don't change this