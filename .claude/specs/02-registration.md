# Spec: Registration

## Overview
This step makes the existing registration form work. Right now `GET /register` only renders `register.html`, and the form posts to a route that does not accept POST. After this step, a visitor can submit their name, email and password. The server checks the input, hashes the password with werkzeug, saves a new row in the `users` table and redirects to the login page with a success message. Registration is the first feature that writes user data. Step 3 (login and logout) needs real accounts to sign in with, so registration has to come first.

## Depends on
- Step 1: Database setup (`users` table, `get_db()`, `init_db()`, `seed_db()` in `database/db.py`)

## Routes
- `GET /register`: renders the registration form (already exists; now handled by the same view as POST). Access: public.
- `POST /register`: checks the form, creates the user and redirects to `/login` with a flash message. If the input is invalid, the form is shown again with an error and the entered name and email kept. Access: public.

## Database changes
No database changes. The `users` table in `database/db.py` already has `name`, `email` (UNIQUE NOT NULL), `password_hash` and `created_at`.

New helper functions in `database/db.py` (no schema change):
- `get_user_by_email(email)`: returns the user row or `None`
- `create_user(name, email, password)`: hashes the password with `generate_password_hash`, inserts the row and returns the new user id

## Templates
- **Create:** none
- **Modify:**
  - `expense-tracker/templates/register.html`: re-fill the `name` and `email` inputs from the submitted values when an error occurs (`value="{{ name or '' }}"`), and add `minlength="8"` to the password input
  - `expense-tracker/templates/login.html`: show flashed messages (success after registration) above the form, using a new `.auth-success` class

## Files to change
- `expense-tracker/app.py`: set `app.secret_key` (read from the `SECRET_KEY` env var, with a dev fallback); change `register()` to accept `["GET", "POST"]`; add validation, user creation, the flash message and the redirect; import `request`, `redirect`, `url_for`, `flash`
- `expense-tracker/database/db.py`: add `get_user_by_email()` and `create_user()`
- `expense-tracker/templates/register.html`: keep entered values and add `minlength`
- `expense-tracker/templates/login.html`: show flash messages
- `expense-tracker/static/css/style.css`: add an `.auth-success` style next to the existing `.auth-error`, using `--accent` / `--accent-light`

## Files to create
None

## New dependencies
No new dependencies. Flask and werkzeug are already installed.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only, never use string formatting in SQL
- Passwords hashed with werkzeug (`generate_password_hash`), never store or log plaintext
- Use CSS variables, never hardcode hex values
- All templates extend `base.html`
- Validate on the server, never rely only on HTML `required` / `minlength`:
  - All three fields are required (after `.strip()` on name and email)
  - Store email lowercased and stripped
  - Email must contain `@` and a `.` after it
  - Password must be at least 8 characters
- Check for duplicate email with `get_user_by_email()` before inserting, and also catch `sqlite3.IntegrityError` as a fallback. Show "An account with that email already exists."
- On error, re-render `register.html` with `error`, `name` and `email`, and never send the password back
- On success, use `redirect(url_for("login"))` (Post/Redirect/Get) and flash "Account created — please sign in."
- Do not log the user in automatically; sessions belong to Step 3
- Always close DB connections (`try/finally`), following the pattern in `db.py`

## Definition of done
- [ ] `GET /register` shows the form as before
- [ ] A valid name, email and password (8+ chars) redirect to `/login`, and the page shows "Account created — please sign in."
- [ ] The new user appears in the `users` table with a hashed `password_hash` (starts with `scrypt:` or `pbkdf2:`, not the plaintext)
- [ ] The email is stored lowercased (registering `Test@Example.com` stores `test@example.com`)
- [ ] Registering with `demo@spendly.com` shows "An account with that email already exists." and creates no new row
- [ ] A password shorter than 8 characters shows an error and creates no row
- [ ] Empty fields (e.g. only spaces in name) show an error and create no row
- [ ] An invalid email (e.g. `abc`) shows an error
- [ ] After an error, the name and email fields keep the entered values and the password field is empty
- [ ] Refreshing the login page after a successful registration does not submit the form again
- [ ] The app starts without errors and existing routes (`/`, `/login`, `/terms`, `/privacy`) still work
