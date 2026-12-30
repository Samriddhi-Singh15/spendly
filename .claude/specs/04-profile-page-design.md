# Spec: Profile Page Design

## Overview
`GET /profile` was a stub. This step replaces it with a designed page showing who the user is, a spending summary, recent transactions and a breakdown by category. It is the first page that requires sign-in. The total spent is the focal point. The page shows fixed sample data, so the layout can be settled before Step 5 connects it to the database.

## Depends on
- Step 1 — Database setup (the demo user used to sign in)
- Step 3 — Login and logout (`user_id` in the session, the signed-in navbar)

## Routes
- `GET /profile` — show the profile page (replaces the stub); a signed-out visitor is redirected to sign in — logged-in

No other new routes.

## Page sections

| Section | Contents |
|---|---|
| Account header | Initials avatar, name, email, "Member since" month; not in a card |
| Summary | One card: total spent as the largest figure, with number of transactions and top category beside it |
| Recent transactions | Date, description with a category badge under it, amount; newest first |
| By category | Name, amount and a bar showing its share of the total; largest first |

Dates are shown like `30 Dec 2026`.
Amounts are shown in rupees with thousands separators and two decimals, for example `₹5,799.00`.

## Sample data
The route defines the data itself: the user "Demo User" (`demo@spendly.com`, member since December 2026), eight transactions dated December 2026 and seven category totals. The total (₹5,799.00) equals both the sum of the transactions and the sum of the categories.

Every signed-in user sees this same data, while the navbar shows their own name. This stays until Step 5.

## Responsive layout

| Width | Layout |
|---|---|
| Above 900px | Summary figures in one row; transactions and categories side by side |
| 601px to 900px | Transactions and categories stack |
| 600px and below | Total takes its own row, with count and top category side by side under it; the table keeps its header and dates may wrap |

## Empty state

| Missing | Shown instead |
|---|---|
| Transactions | "No transactions yet. Your expenses will appear here once they are recorded." |
| Categories, or a total of zero | "No spending to break down yet." |
| Top category | "None yet" |

No link to adding an expense until that step exists.

## Database changes
No database changes. The page does not query the database.

## Templates
**Create:**
- `templates/profile.html` — extends `base.html` and loads `profile.css` through the `head` block

**Modify:** `templates/landing.html` — the welcome message moves to the profile page.

## Files to change
- `app.py` — the `/profile` route, the `display_date` template filter, and `Cache-Control: no-store` on it so the Back button does not show it after sign-out
- `tests/test_login_logout.py` — shared fixtures move to `tests/conftest.py`; sign-in now expects `/profile`
- `templates/landing.html`, `static/css/landing.css` — remove the welcome message

## Files to create
- `templates/profile.html`
- `static/css/profile.css`
- `tests/conftest.py`
- `tests/test_profile.py`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Page styles go in `profile.css`; no `<style>` tags or `style` attributes
- Category bars use `<progress>`, so their width needs no inline style or JavaScript
- Use `url_for()` for every internal link and redirect
- Do not implement any expense route
- Adding a link to the profile page in the navbar is not part of this step
- Sign-in, and visiting `/login` or `/register` while signed in, redirect to `/profile` (this replaces the landing page destination in Step 3)
- The one-time "Welcome back, <name>!" message shows on the profile page
- The landing page stays reachable while signed in

## Definition of done
- [ ] Visiting `/profile` while signed out redirects to `/login`
- [ ] Signing in lands on `/profile` with the welcome message, gone on refresh
- [ ] Visiting `/login` or `/register` while signed in redirects to `/profile`
- [ ] Signing in as `demo@spendly.com` / `demo123` and visiting `/profile` shows all four sections
- [ ] There are eight transactions and seven categories
- [ ] Dates read like `30 Dec 2026`
- [ ] With no data, the empty state messages appear instead of the table and bars
- [ ] Long names, emails and descriptions wrap
- [ ] The transactions table keeps its column headers at every width
- [ ] The total matches the sum of the transactions and of the categories
- [ ] Categories are listed from largest to smallest
- [ ] The layout matches the table above at each width, with no horizontal page scrolling
- [ ] After signing out, the Back button does not show the profile page
- [ ] The app starts without errors and the other pages still load
- [ ] All tests pass and leave the local `spendly.db` unchanged
