# Spec: Edit Expense

## Overview
A signed-in user changes one of their own expenses.

## Depends on
Step 7.

## Routes
- `GET, POST /expenses/<id>/edit` — pre-filled form, then save and return to the profile — logged-in

## Database changes
No schema changes. New `get_expense(expense_id, user_id)` and
`update_expense(expense_id, user_id, ...)`, both filtered by owner.

## Behaviour
- The form is the Step 7 form, filled with the stored values, with the same
  rules and CSRF check
- An id that does not exist, or belongs to someone else, gives 404 for both
  GET and POST, so ids reveal nothing
- Each transaction on the profile has an "Edit" link

## Files to change
`app.py`, `database/db.py`, `templates/profile.html`, `static/css/profile.css`

## Files to create
`tests/test_edit_expense.py`

## Definition of done
- [ ] The form shows the stored values and saving updates that expense only
- [ ] Another user's expense cannot be seen or changed
- [ ] Invalid input changes nothing
- [ ] All tests pass against a temporary database
