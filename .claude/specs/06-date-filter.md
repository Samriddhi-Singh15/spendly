# Spec: Profile Date Filter

## Overview
The profile page can be limited to a date range.

## Depends on
Step 5.

## Routes
- `GET /profile?from=YYYY-MM-DD&to=YYYY-MM-DD` — logged-in

## Database changes
None. `get_expenses` and `get_category_totals` take optional `start` and `end`.

## Behaviour
- Both dates are inclusive and either may be left empty
- Total, count, top category, transactions and breakdown all follow the range
- The form keeps the chosen dates; "Clear" returns to everything
- A date that is not a real `YYYY-MM-DD` day, or a start after the end, shows an
  error and all expenses
- A range with no expenses shows "No expenses in these dates."
- A plain GET form: no JavaScript

## Files to change
`app.py`, `database/db.py`, `templates/profile.html`, `static/css/profile.css`

## Files to create
`tests/test_date_filter.py`

## Definition of done
- [ ] Each bound works alone and together, inclusive
- [ ] Bad input shows an error without crashing
- [ ] The filter never shows another user's expenses
- [ ] All tests pass against a temporary database
