# Spec: Profile Backend Connection

## Overview
`/profile` shows the signed-in user's own details and expenses in place of the Step 4 sample data.

## Depends on
Steps 1, 3 and 4.

## Routes
- `GET /profile` — unchanged URL, now reads the database — logged-in

## Database changes
None. New helpers in `database/db.py`, each scoped to one user:
- `get_user_by_id(user_id)`
- `get_expenses(user_id)` — newest date first
- `get_category_totals(user_id)` — name, amount, count; largest first

## Behaviour
- Name, initials, email and "Member since" come from the user's row
- Every expense of the user is listed, newest first
- Total, count and top category are derived from the category totals
- An expense without a description shows its category name
- A session pointing at a user that no longer exists is cleared and sent to sign in

## Empty state
A user with no expenses sees a total of ₹0.00, "None yet" as top category, and
"No transactions yet. Your expenses will appear here once they are recorded."

## Files to change
`app.py`, `database/db.py`, `templates/profile.html`, `tests/test_profile.py`

## Definition of done
- [ ] Two users each see only their own details and expenses
- [ ] A new account sees the empty state
- [ ] Total equals the sum of the listed transactions and of the categories
- [ ] All tests pass against a temporary database
