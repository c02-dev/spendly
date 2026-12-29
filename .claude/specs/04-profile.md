# Spec: Profile

## Overview
This step replaces the `/profile` placeholder with a real page for the signed-in user. Right now login redirects to `/profile`, but that route returns the string "Profile page — coming in Step 4" and anyone can open it, signed in or not. After this step, `/profile` is the user's home page after sign-in. It shows their name, email and the month they joined, plus three summary figures from their own expenses: total spent, number of expenses and top category. This step also adds a reusable `login_required` decorator. Spec 03 left that decorator for this step, and Steps 7–9 (add, edit and delete expense) will reuse it to protect their routes.

## Depends on
- Step 1: Database setup (`users` and `expenses` tables, `get_db()`, demo user with 8 seeded expenses)
- Step 2: Registration (users exist to sign in with)
- Step 3: Login and logout (`session["user_id"]`, `get_user_by_id()`, `current_user_name` context processor, stale-session clearing)

## Routes
- `GET /profile`: shows the signed-in user's account details and spending summary (replaces the placeholder). Access: logged-in. Signed-out visitors are redirected to `/login` with the flash message "Please sign in to continue."

No other new routes. The expense placeholder routes (`/expenses/...`) stay unchanged and unprotected until their own steps.

## Database changes
No database changes. The `users` table already has `name`, `email` and `created_at`, and `expenses` has `user_id`, `amount` and `category`.

New helper function in `database/db.py` (no schema change):
- `get_expense_summary(user_id)`: returns a dict with `count` (number of expenses), `total` (sum of `amount`, `0.0` when there are none) and `top_category` (the category with the highest total amount, or `None` when there are no expenses). Use `COALESCE(SUM(amount), 0)` and a `GROUP BY category ORDER BY SUM(amount) DESC LIMIT 1` query. Every query filters by `user_id = ?`.

## Templates
- **Create:**
  - `expense-tracker/templates/profile.html`: extends `base.html`. Sections:
    - Header with the user's name (display font) and "Member since <Month YYYY>", formatted from `created_at`
    - Account card: name and email
    - Summary row of three stat tiles: "Total spent" (`₹` plus the amount to 2 decimal places, e.g. `₹231.54`), "Expenses" (count) and "Top category" (name, or "—" when there are no expenses)
    - Empty state: when the user has no expenses, show a short line such as "No expenses yet." instead of the zero-value tiles, or alongside them
    - Shows flashed messages, using the same markup as `login.html`
- **Modify:**
  - `expense-tracker/templates/base.html`: make the navbar greeting "Hi, {{ current_user_name }}" a link to `url_for('profile')`

## Files to change
- `expense-tracker/app.py`:
  - Add a `login_required` decorator (with `functools.wraps`). If `session.get("user_id")` is missing or the user no longer exists, flash "Please sign in to continue." and redirect to `url_for("login")`.
  - Replace the `profile()` placeholder. Decorate it with `@login_required`, load the user with `get_user_by_id()` and the summary with `get_expense_summary()`, format the member-since month, and render `profile.html`.
  - Import `get_expense_summary`.
- `expense-tracker/database/db.py`: add `get_expense_summary()`
- `expense-tracker/templates/base.html`: the navbar greeting links to the profile page
- `expense-tracker/static/css/style.css`: add a `/* Profile */` section with styles for the profile header, account card and stat tiles. Use only the existing CSS variables (`--paper-card`, `--border`, `--accent`, `--accent-2`, `--radius-md`, `--font-display`, etc.) and add a responsive rule so the tiles stack on narrow screens
- `CLAUDE.md`: mark Step 4 as done in the roadmap table once it is merged

## Files to create
- `expense-tracker/templates/profile.html`

## New dependencies
No new dependencies. `functools.wraps` is in the standard library.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only, never use string formatting in SQL
- Passwords hashed with werkzeug (this step does not touch passwords; never send `password_hash` to the template)
- Use CSS variables, never hardcode hex values
- All templates extend `base.html`
- Every expense query filters by the signed-in user's `user_id`, so a user never sees another user's data
- Take `user_id` from the session only, never from a query string or form field
- Keep SQL in `database/db.py`. The route calls helper functions and holds no SQL.
- Always close DB connections in `try/finally`, following the pattern in `db.py`
- Parse `created_at` (`YYYY-MM-DD HH:MM:SS`) in Python, e.g. `datetime.strptime(...).strftime("%B %Y")`. Fall back to hiding the line if it can't be parsed.
- Put `login_required` in `app.py` so Steps 7–9 can import or reuse it. Don't apply it to the expense placeholder routes yet.
- Out of scope: editing the profile, changing the password, listing expenses, charts or date filters. Those belong to later steps.

## Definition of done
- [ ] Visiting `/profile` while signed out redirects to `/login`, and the page shows "Please sign in to continue."
- [ ] Signing in as `demo@spendly.com` / `demo123` lands on `/profile` and shows "Demo User", `demo@spendly.com` and "Member since <current month and year>"
- [ ] The demo user's profile shows "Total spent" `₹231.54`, "Expenses" `8` and "Top category" `Bills` (the seed data sums to 231.54, and Bills at ₹85.00 is the largest)
- [ ] A newly registered user with no expenses sees `₹0.00`, `0` and "—" (or the empty-state message), and the page doesn't error
- [ ] Two different users each see only their own totals
- [ ] The navbar greeting "Hi, <name>" links to `/profile`
- [ ] After signing out, visiting `/profile` redirects to `/login` again
- [ ] Deleting `expense_tracker.db` while signed in and reloading `/profile` redirects to `/login` (stale session) instead of crashing
- [ ] The page uses only CSS variables (no hex values in the new CSS) and the tiles stack on a narrow window
- [ ] The app starts without errors and existing routes (`/`, `/register`, `/login`, `/logout`, `/terms`, `/privacy`) still work
