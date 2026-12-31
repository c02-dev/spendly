# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Spendly is a personal expense tracker built in Flask + SQLite, one roadmap step at a time (a course project). Amounts are in rupees (₹). Each step gets a spec in `.claude/specs/`, then a feature branch and a PR into `main`.

## Layout

The git root is **not** the app root. All application code lives in the inner `expense-tracker/` folder (`app.py`, `database/`, `templates/`, `static/`, `requirements.txt`, `venv/`). Paths like `app.py` or `database/db.py` in specs and slash commands are relative to that inner folder. `__MACOSX/`, `file.md` and `file.txt` at the root are leftover notes and archive junk, not part of the app.

## Commands

Run from the inner `expense-tracker/` folder (PowerShell on Windows):

```
.\venv\Scripts\Activate.ps1          # activate the venv (Python 3.14)
pip install -r requirements.txt      # Flask 3.1, Werkzeug 3.1, pytest, pytest-flask
python app.py                        # dev server, debug mode, http://127.0.0.1:5001
pytest                               # run tests
pytest tests/test_file.py::test_name # run a single test
```

Tests live in `tests/`. `pytest.ini` puts the app folder on the import path. `tests/conftest.py` points `database.db.DB_PATH` at a temp file before importing `app`, and gives each test a fresh seeded database through pytest-flask's `app` fixture. Tests never touch the real `expense_tracker.db`. There is no linter configured.

`expense_tracker.db` is created in the inner folder on startup and is gitignored. Delete it to reset to the seed data.

## Architecture

- **`app.py`**: every route lives in this one file. At import time it calls `init_db()` and `seed_db()` inside an app context, so starting the app creates the schema and the demo data. A `context_processor` injects `current_user_name` into every template. It also clears stale sessions whose user no longer exists. Placeholder routes return plain strings that name the step that will implement them.
- **`database/db.py`**: raw `sqlite3` only. `get_db()` returns a connection with `sqlite3.Row` rows and `PRAGMA foreign_keys = ON`. Every helper opens its own connection and closes it in `try/finally`. Add new queries here as functions; routes don't hold SQL. `CATEGORIES` is the fixed list of expense categories.
- **Schema**: `users(id, name, email UNIQUE, password_hash, created_at)` and `expenses(id, user_id → users.id, amount REAL, category, date TEXT YYYY-MM-DD, description NULL, created_at)`.
- **Seed**: `seed_db()` runs only when `users` is empty. It inserts `demo@spendly.com` / `demo123` and 8 expenses dated in the current month.
- **Auth**: Flask session. Login does `session.clear()` and then sets `session["user_id"]` and `session["user_name"]`. Logout clears the session. Passwords use `werkzeug.security` (`generate_password_hash` / `check_password_hash`). Emails are stripped and lowercased before lookup or insert. `SECRET_KEY` comes from the environment, with a dev fallback.
- **Templates**: all extend `templates/base.html` (navbar that changes with sign-in state, footer with `/terms` and `/privacy`). Form errors re-render the template with `error=` and the user's values kept, returning a 4xx status. Successful POSTs `flash()` and redirect.
- **Styling**: `static/css/style.css` defines design tokens as CSS variables in `:root` (`--ink*`, `--paper*`, `--accent*`, `--danger*`, `--border*`, `--font-display`/`--font-body` = DM Serif Display / DM Sans, `--radius-*`). Use these variables and never hardcode hex values. `static/js/main.js` is empty.

## Roadmap

| Step | Feature | Status |
|------|---------|--------|
| 1 | Database setup | Done |
| 2 | Registration | Done |
| 3 | Login and logout | Done |
| 4 | Profile page (`/profile`) | Done |
| 5 | Backend connection (recent expenses and category breakdown on `/profile`) | In progress |
| 6 | Not yet defined | |
| 7 | Add expense (`/expenses/add`) | Not started (placeholder) |
| 8 | Edit expense (`/expenses/<id>/edit`) | Not started (placeholder) |
| 9 | Delete expense (`/expenses/<id>/delete`) | Not started (placeholder) |

The landing page also promises per-month breakdowns and date-range filtering, which step 6 likely covers. Update this table when a step is merged.

## Conventions

- No SQLAlchemy or other ORMs. Use parameterised queries only and never string-format SQL.
- Hash passwords with werkzeug.
- Store amounts as REAL and dates as `YYYY-MM-DD` text.
- Each step: `/create-spec <n> <name>` creates the `feature/<slug>` branch and `.claude/specs/<NN>-<slug>.md`, then implementation follows in Plan Mode. Plans go in `.claude/plans/` (gitignored).
- Don't build features that belong to a later step. Specs scope each step tightly.
- Slash commands in `.claude/commands/`: `create-spec`, `seed-user`, `seed-expense`.
