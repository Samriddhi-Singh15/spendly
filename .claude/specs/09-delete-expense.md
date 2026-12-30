# Spec: Delete Expense

## Overview
A signed-in user removes one of their own expenses.

## Depends on
Step 8.

## Routes
- `POST /expenses/<id>/delete` — delete and return to the profile — logged-in

`GET` is not allowed (405), so a link or prefetch can never delete.

## Database changes
No schema changes. New `delete_expense(expense_id, user_id)`, filtered by owner.

## Behaviour
- Each transaction has a "Delete" button in its own form with the CSRF token
- `static/js/main.js` asks for confirmation before sending any form that has a
  `data-confirm` attribute; cancelling keeps the expense
- Without JavaScript the button deletes immediately
- A missing or someone else's expense gives 404

## Files to change
`app.py`, `database/db.py`, `templates/profile.html`, `static/css/profile.css`,
`static/js/main.js`, `tests/test_login_logout.py` (the profile page now creates
the CSRF token in the session)

## Files to create
`tests/test_delete_expense.py`

## Definition of done
- [ ] Confirming deletes that expense only; cancelling deletes nothing
- [ ] GET does not delete
- [ ] Another user's expense cannot be deleted
- [ ] All tests pass against a temporary database
