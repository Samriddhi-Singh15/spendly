# Spec: Registration

## Overview
`GET /register` already renders a sign-up form, but submitting it fails because no route accepts `POST`. This step makes the form work: it adds a confirm password field, validates the input, stores a new user with a hashed password and sends them to the sign-in page. It builds on the database layer and provides real accounts for the sign-in and session features that follow.

## Depends on
- Step 1 — Database setup (`users` table, `get_db()`, `init_db()`)

## Routes
- `GET /register` — show the registration form (already implemented) — public
- `POST /register` — validate input, create the user, redirect to sign in — public

No other new routes. Signing in, sessions and logout are out of scope.

## Form fields

| Field | `name` | Trimmed | Refilled after an error |
|---|---|---|---|
| Full name | `name` | yes | yes |
| Email address | `email` | yes, and lowercased | yes |
| Password | `password` | no | no |
| Confirm password | `confirm_password` | no | no |

A field missing from the request is treated as empty.

## Validation
All checks run on the server. They run in this order and the first failure wins.

| Check | Message | Status |
|---|---|---|
| All four fields are filled in | All fields are required. | 400 |
| Email is one `@` with text on both sides, no whitespace (no dot required) | Enter a valid email address. | 400 |
| Password is at least 8 characters | Password must be at least 8 characters. | 400 |
| Confirm password equals password exactly | Passwords do not match. | 400 |
| Email is not already registered | An account with that email already exists. | 409 |

An error re-renders `register.html` with the message. Success redirects to `url_for('login', registered=1)`, so no `SECRET_KEY` or `flash()` is needed yet.

## Database changes
No schema changes. `users` in `database/db.py` already has `name`, `email` (`UNIQUE NOT NULL`), `password_hash` and `created_at`.

Add one helper to `database/db.py`:
- `create_user(name, email, password)` — hashes the password, inserts the row, closes the connection and returns the new user id.
- Returns `None` only for a duplicate email (from the `UNIQUE` constraint, so there is no check-then-insert race). Any other `sqlite3.IntegrityError` is re-raised.
- Expects an already normalised email, because `UNIQUE` is case-sensitive.

## Templates
**Create:** none.

**Modify:**
- `templates/register.html`
  - Use `url_for('register')` for the form action
  - Add the confirm password field
  - Keep the entered name and email after an error
  - Add `minlength="8"` to the password input
- `templates/login.html`
  - Show "Account created. Please sign in." when the URL has `?registered=1`

## Files to change
- `app.py`
- `database/db.py`
- `templates/register.html`
- `templates/login.html`
- `static/css/style.css` (`.auth-success`, using `--accent-light` and `--accent`)

## Files to create
None.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- All DB logic lives in `database/db.py`; the route only reads the form, validates and calls `create_user`
- Use `url_for()` for every internal link and redirect
- The password match check is server-side; no JavaScript is needed
- Do not implement `POST /login` or any stub route
- CSRF protection is not part of this step

## Definition of done
- [ ] `GET /register` shows the form with all four fields
- [ ] A valid submission lands on the sign-in page with the success message
- [ ] The new row is in `users`, with a lowercase email and a hashed password
- [ ] Registering the same email again, in any letter case, shows the duplicate error and adds no row
- [ ] A 7-character password (with matching confirmation) sent with browser validation bypassed shows the length error and adds no row
- [ ] Different passwords, including a difference of one trailing space, show "Passwords do not match." and add no row
- [ ] A blank or spaces-only name, or an empty confirmation, shows the required-fields error and adds no row
- [ ] After an error, name and email are still filled in and both password fields are empty
- [ ] The app starts without errors and the other pages still load
- [ ] Testing leaves the tracked `spendly.db` unchanged

## Note for the sign-in step
The demo password `demo123` is 7 characters, so sign-in must not apply the 8-character rule. It must lowercase the email before looking it up.
