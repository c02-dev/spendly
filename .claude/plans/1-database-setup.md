# Plan: Step 1 — Database Setup

## Context
Spendly's data layer is a stub: `expense-tracker/database/db.py` holds only comments. Spec `.claude/specs/1-database-setup.md` asks for a working SQLite layer (`get_db`, `init_db`, `seed_db`) wired into app startup. Authentication, profile and expense features all build on it.

The app code lives in the nested folder `expense-tracker/` (next to `venv/`). The spec and plan files live in the outer `.claude/` folder.

## Decisions
- **DB filename:** `expense_tracker.db` in `expense-tracker/` (the project root, next to `app.py`). `.gitignore` already ignores this name, so the database won't be committed. The path is built from `os.path.dirname(__file__)`, so it doesn't depend on the working directory.
- **Seed dates:** worked out at runtime from `date.today()`, using days 1–8 of the current month (`date.today().replace(day=N).isoformat()`). Days 1–8 always exist, and the dates stay in YYYY-MM-DD format.

## Changes

### 1. `expense-tracker/database/db.py` (replace the stub)
- Imports: `os`, `sqlite3`, `datetime.date`, `werkzeug.security.generate_password_hash`.
- `DB_PATH = os.path.join(<project root>, "expense_tracker.db")`
- `CATEGORIES = ["Food", "Transport", "Bills", "Health", "Entertainment", "Shopping", "Other"]`
- `get_db()`: `sqlite3.connect(DB_PATH)`, set `row_factory = sqlite3.Row`, run `PRAGMA foreign_keys = ON`, return the connection.
- `init_db()`: one `executescript` containing both `CREATE TABLE IF NOT EXISTS` statements, matching the spec schema:
  - `users(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at TEXT DEFAULT (datetime('now')))`
  - `expenses(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id), amount REAL NOT NULL, category TEXT NOT NULL, date TEXT NOT NULL, description TEXT, created_at TEXT DEFAULT (datetime('now')))`
  - Commit, then close the connection in a `finally` block.
- `seed_db()`:
  - Return early if `SELECT COUNT(*) FROM users` is greater than 0.
  - Insert the demo user (`Demo User`, `demo@spendly.com`, `generate_password_hash("demo123")`) with `?` placeholders, and keep `cursor.lastrowid`.
  - Insert 8 expenses with `executemany` and `?` placeholders. Amounts are floats, and the categories cover all 7 values (Food appears twice). Dates are days 1–8 of the current month.
  - Commit, then close in a `finally` block.
- No string formatting anywhere in the SQL.

### 2. `expense-tracker/app.py`
- Add `from database.db import get_db, init_db, seed_db` (`database/__init__.py` already exists).
- After `app = Flask(__name__)`, add:
  ```python
  with app.app_context():
      init_db()
      seed_db()
  ```
- Leave all routes unchanged.

## Verification
From `expense-tracker/` with the venv active:
1. `python -c "import app"` runs without errors and creates `expense_tracker.db`.
2. Running it a second time leaves exactly 1 user and 8 expenses (no duplicates).
3. A quick Python check with `get_db()` confirms:
   - `row["email"]` access works, and `check_password_hash(row["password_hash"], "demo123")` returns True.
   - `SELECT DISTINCT category` returns all 7 categories, and every date matches `YYYY-MM-DD`.
   - Inserting `demo@spendly.com` again raises `sqlite3.IntegrityError` (UNIQUE).
   - Inserting an expense with `user_id=9999` raises `sqlite3.IntegrityError` (FOREIGN KEY).
4. `python app.py` starts, and `http://localhost:5001/` still renders.
