# Spec: Login and Logout

## Overview
`GET /login` already renders a sign-in form, but submitting it fails because no route accepts `POST`, and `/logout` is still a stub. This step lets a registered user sign in with their email and password, keeps them signed in with Flask's session and lets them sign out. It turns the accounts created in Step 2 into real sessions, which the profile and expense steps rely on to know who the user is.

## Depends on
- Step 1 — Database setup (`users` table, `get_db()`, `init_db()`, `seed_db()`)
- Step 2 — Registration (`create_user()`, lowercased emails, hashed passwords)

## Routes
- `GET /login` — show the sign-in form (already implemented); a signed-in user is redirected to the landing page — public
- `POST /login` — check the credentials, start a session, redirect to the landing page — public
- `GET /logout` — clear the session, redirect to the landing page (replaces the stub) — public, safe to visit when signed out

`GET` and `POST /register` also redirect a signed-in user to the landing page.

The landing page is the destination after sign-in because `/profile` is still a stub (Step 4).

## Form fields

| Field | `name` | Trimmed | Refilled after an error |
|---|---|---|---|
| Email address | `email` | yes, and lowercased | yes |
| Password | `password` | no | no |

A field missing from the request is treated as empty.

## Validation
Checks run on the server, in this order, and the first failure wins.

| Check | Message | Status |
|---|---|---|
| Both fields are filled in | All fields are required. | 400 |
| The email exists and the password matches its hash | Invalid email or password. | 401 |

An unknown email and a wrong password give the same message and status. Sign-in does not apply the 8-character password rule, because the demo password `demo123` is 7 characters.

## Session
- On success, call `session.clear()`, then store `user_id` and `user_name`
- `app.secret_key` comes from the `SECRET_KEY` environment variable. If it is unset, use `secrets.token_hex(32)`. Never commit a fixed key
- With the fallback key, restarting the server (including a debug reload) signs everyone out
- The session is a browser-session cookie; there is no "remember me"
- After a successful sign-in, the landing page shows "Welcome back, <name>!" once, using `flash()` and the `.auth-success` style. It is gone on refresh

## Database changes
No schema changes. `users` in `database/db.py` already has `email` and `password_hash`.

Add one helper to `database/db.py`:
- `get_user_by_email(email)` — returns the user row (`id`, `name`, `email`, `password_hash`) or `None`, and closes the connection. Expects an already lowercased email.

## Templates
**Create:** none.

**Modify:**
- `templates/login.html`
  - Replace the hardcoded `action="/login"` with `url_for('login')`
  - Keep the entered email after an error
- `templates/base.html`
  - Signed out: show "Sign in" and "Get started", as now
  - Signed in: show the user's name and a "Sign out" link to `url_for('logout')`

## Files to change
- `app.py`
- `database/db.py`
- `templates/login.html`
- `templates/base.html`
- `static/css/style.css` (`.nav-user`, for the signed-in name)

## Files to create
None.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug; verify with `check_password_hash`
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- All DB logic lives in `database/db.py`; the route only reads the form, checks the credentials and sets the session
- Use `url_for()` for every internal link and redirect
- Never store the password or its hash in the session
- Do not implement `/profile` or any expense route
- No "login required" decorator, since no protected page exists yet
- CSRF protection is not part of this step

## Definition of done
- [ ] Signing in as `demo@spendly.com` / `demo123` lands on the landing page, with the name and "Sign out" in the navbar
- [ ] A newly registered account can sign in
- [ ] The email works in any letter case and with surrounding spaces
- [ ] A wrong password and an unknown email both show "Invalid email or password." with status 401
- [ ] An empty field sent with browser validation bypassed shows "All fields are required." with status 400
- [ ] After an error, the email is still filled in and the password field is empty
- [ ] The signed-in state persists across page loads
- [ ] Visiting `/login` or `/register` while signed in redirects to the landing page
- [ ] "Sign out" returns to the landing page with the signed-out navbar
- [ ] Visiting `/logout` while signed out redirects without an error
- [ ] The "Account created. Please sign in." message still appears after registration
- [ ] The app starts without errors and the other pages still load
- [ ] Testing leaves the tracked `spendly.db` unchanged
