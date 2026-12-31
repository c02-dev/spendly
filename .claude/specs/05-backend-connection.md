# Spec: Backend Connection

## Overview
This step connects the rest of the profile page to the user's real expense data. After Step 4, `/profile` reads the account details and three summary figures from the database, but the expenses behind those figures are not visible anywhere in the app. This step adds two sections to the page, both filled by new query helpers in `database/db.py`: a "Recent expenses" table and a "Spending by category" breakdown. It delivers the per-category breakdown promised on the landing page. It also gives Steps 7–9 (add, edit and delete expense) a place where their changes show up.

## Depends on
- Step 1: Database setup (`expenses` table, `get_db()`, 8 seeded demo expenses)
- Step 3: Login and logout (`session["user_id"]`)
- Step 4: Profile (`/profile`, `login_required`, `get_expense_summary()`, `profile.html`)

## Routes
No new routes. The existing `GET /profile` (logged-in) passes two more values to its template.

## Database changes
No database changes. `expenses` already has `user_id`, `amount`, `category`, `date` and `description`.

New helper functions in `database/db.py` (no schema change):
- `get_recent_expenses(user_id, limit=10)`: returns the user's newest expenses as rows with `date`, `description`, `category` and `amount`, using `ORDER BY date DESC, id DESC LIMIT ?`. Returns an empty list when there are none.
- `get_category_totals(user_id)`: returns one row per category the user has spent in, with `category` and `total`, using `GROUP BY category ORDER BY total DESC, category`. Returns an empty list when there are none.

Change to an existing helper:
- `get_expense_summary(user_id)`: add `category` as a tie-break to the top-category query (`ORDER BY SUM(amount) DESC, category`), so "Top category" always matches the first row of the breakdown.

## Templates
- **Create:** none
- **Modify:**
  - `expense-tracker/templates/profile.html`: below the stat tiles, when `summary.count` is above 0, show:
    - "Spending by category": one line per category with its name, a native `<progress>` bar (`value` = category total, `max` = `summary.total`, with an `aria-label` naming the category) and the amount
    - "Recent expenses": a table with the columns Date, Description, Category and Amount. Show "—" when the description is empty.
    - When there are no expenses, hide both sections and keep the existing "No expenses yet." line

## Files to change
- `expense-tracker/database/db.py`: add the two helpers and the tie-break
- `expense-tracker/app.py`: import the helpers and pass `expenses` and `category_totals` from `profile()`
- `expense-tracker/templates/profile.html`: add the two sections
- `expense-tracker/static/css/style.css`: extend the profile styles for the breakdown and the table, including narrow screens
- `expense-tracker/tests/test_profile.py`: add tests for the breakdown, ordering, the 10-row limit, the empty state and separation between users
- `CLAUDE.md`: in the roadmap table, mark Step 4 as done (it is merged but still listed as "Not started") and name Step 5 "Backend connection". Mark Step 5 as done once it is merged.

## Files to create
None

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only, including the `LIMIT` value. Never use string formatting in SQL.
- Passwords hashed with werkzeug (this step does not touch passwords; never send `password_hash` to the template)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Keep SQL in `database/db.py`, and close connections in `try/finally` like the existing helpers
- Every expense query filters by `user_id`, and `user_id` comes only from the session
- Show amounts as `₹` with 2 decimal places, the same way as the "Total spent" tile
- Show dates as stored (`YYYY-MM-DD`)
- Leave Jinja autoescaping on. Never use `| safe` on descriptions or categories.
- Keep the existing stat tile markup, because the Step 4 tests check it
- Out of scope: date filters, per-month breakdowns, pagination, chart libraries, and add, edit or delete links

## Definition of done
- [ ] Signed in as `demo@spendly.com` on freshly seeded data, "Recent expenses" shows 8 rows, with "Groceries" (`₹32.40`) first and "Lunch at cafe" (`₹12.50`) last
- [ ] The seeded expense with no description (Other, `₹8.00`) shows "—", not "None"
- [ ] "Spending by category" lists, in order: Bills `₹85.00`, Shopping `₹49.90`, Food `₹44.90`, Health `₹24.99`, Entertainment `₹15.00`, Other `₹8.00`, Transport `₹3.75`
- [ ] The first category in the breakdown matches the "Top category" tile, including when two categories have equal totals
- [ ] A user with more than 10 expenses sees only the 10 newest, while the tiles and the breakdown still count all of them
- [ ] A newly registered user sees "No expenses yet." and neither new section
- [ ] Two different users each see only their own expenses and category totals
- [ ] A description containing `<script>` appears as plain text
- [ ] Visiting `/profile` while signed out still redirects to `/login`
- [ ] On a narrow window, the breakdown and table stay readable and the page body does not scroll sideways
- [ ] The new CSS contains no hex values
- [ ] `pytest` passes, including the existing Step 4 tests
