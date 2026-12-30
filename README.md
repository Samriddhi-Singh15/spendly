# Spendly

Spendly is a lightweight personal expense tracker. Create an account, record what
you spend, and see where your money goes, in rupees.

## Live demo

<https://spendly-1-jsbi.onrender.com>

Sign in with `demo@spendly.com` / `demo123`.

The first load can take about a minute. This is a demo site, so data resets regularly.

## Features

- Register, sign in and sign out
- A profile page with your total spent, number of transactions, top category,
  transaction list and spending by category
- Filter the profile page by date range
- Add, edit and delete expenses, with a confirmation before deleting
- Each user can see and change only their own expenses

## Tech used

- Python 3.10+ and Flask
- SQLite, using the built-in `sqlite3` module
- Jinja2 templates, plain CSS and vanilla JavaScript
- pytest and pytest-flask

## How to run it

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open <http://localhost:5001>.

On first run the app creates `spendly.db`. If it has no users, it also adds a demo
account with sample expenses: `demo@spendly.com` / `demo123`.

Set the `SECRET_KEY` environment variable to stay signed in across restarts.
`python app.py` starts Flask in debug mode, so use it for local development only.

## How to run the tests

```bash
pytest
```

The tests use a temporary database and do not change `spendly.db`.

## Screenshots

### Home page

![Spendly home page](docs/screenshots/home.png)

### Profile page

![Profile page with total spent, date filter and transactions](docs/screenshots/profile.png)
