# Spec: Add Expense

## Overview
A signed-in user records an expense.

## Depends on
Step 5.

## Routes
- `GET, POST /expenses/add` — form, then save and return to the profile — logged-in

## Database changes
No schema changes. New `create_expense(...)` helper and a `CATEGORIES` list.

## Form fields
| Field | Rule |
|---|---|
| amount | Required, digits with up to 2 decimals, more than 0 and at most 1,00,00,000 |
| category | One of Food, Transport, Bills, Health, Entertainment, Shopping, Other |
| date | Required real date; defaults to today; future dates are allowed |
| description | Optional, at most 200 characters |

A rejected form returns 400 with a message and keeps what was typed.

## Security
- The owner is always the signed-in user, never a form field
- The form carries a per-session CSRF token; a POST without it gets 400
- The session cookie is `SameSite=Lax`; the form page is not cached

## Templates
**Create:** `templates/expense_form.html`
**Modify:** `templates/profile.html` — "Add expense" button, success message

## Files to change
`app.py`, `database/db.py`, `templates/profile.html`, `static/css/profile.css`

## Files to create
`templates/expense_form.html`, `static/css/expense.css`, `tests/test_add_expense.py`

## Definition of done
- [ ] A valid expense appears on the profile with a success message
- [ ] Invalid input saves nothing
- [ ] Signed-out visitors are sent to sign in
- [ ] All tests pass against a temporary database
