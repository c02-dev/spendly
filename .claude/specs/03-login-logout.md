# Spec: Login and Logout

## Overview
This step makes sign-in and sign-out work. Right now `GET /login` only renders `login.html`: the form posts to a route that does not accept POST, and `/logout` returns a placeholder string. After this step, a registered user can sign in with their email and password. The server checks the password hash with werkzeug, stores the user's id and name in the Flask session and redirects to `/profile`. Logging out clears the session and returns to the landing page. The navbar shows different links depending on whether someone is signed in. Login comes right after registration because Step 4 (profile) and every expense step after it need to know who the current user is.

## Depends on
- Step 1: Database setup (`users` table, `get_db()`, demo user `demo@spendly.com` / `demo123`)
- Step 2: Registration (`get_user_by_email()`, `app.secret_key`, flash messages on `login.html`)

## Routes
- `GET /login`: renders the sign-in form. If the user is already signed in, redirects to `/profile`. Access: public.
- `POST /login`: checks the email and password. On success, sets the session and redirects to `/profile`. On failure, re-renders the form with an error and the entered email kept. Access: public.
- `GET /logout`: clears the session, flashes "You have been signed out." and redirects to `/` (replaces the placeholder). Access: public (safe to call when not signed in).

`/profile` stays a placeholder (Step 4), but it becomes the redirect target after login.

## Database changes
No database changes. The `users` table already has `email` and `password_hash`, and `get_user_by_email()` already exists in `database/db.py`.

New helper function in `database/db.py` (no schema change):
- `get_user_by_id(user_id)`: returns the user row or `None` (used to load the current user and to drop stale sessions whose user no longer exists)

## Templates
- **Create:** none
- **Modify:**
  - `expense-tracker/templates/login.html`: re-fill the `email` input from the submitted value on error (`value="{{ email or '' }}"`); the form action uses `url_for('login')`
  - `expense-tracker/templates/base.html`: in `.nav-links`, when a user is signed in show "Hi, {{ name }}" and a "Sign out" link to `url_for('logout')`; otherwise show the current "Sign in" / "Get started" links. Show flashed messages on pages other than login (e.g. the sign-out message on the landing page), or add the flash block to `landing.html`

## Files to change
- `expense-tracker/app.py`: import `session`; change `login()` to accept `["GET", "POST"]` with validation, password check, `session.clear()` then set `session["user_id"]` and `session["user_name"]`; replace the `logout()` placeholder; add a `context_processor` that exposes the current user name (or `None`) to all templates
- `expense-tracker/database/db.py`: add `get_user_by_id()`
- `expense-tracker/templates/login.html`: keep the entered email
- `expense-tracker/templates/base.html`: navbar links depend on sign-in state; flash messages
- `expense-tracker/static/css/style.css`: styles for the navbar greeting and the flash message outside the auth card (if needed), using existing CSS variables

## Files to create
None

## New dependencies
No new dependencies. Flask sessions and `werkzeug.security.check_password_hash` are already available.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only, never use string formatting in SQL
- Passwords hashed with werkzeug: verify with `check_password_hash`, never compare plaintext, never log the password
- Use CSS variables, never hardcode hex values
- All templates extend `base.html`
- Lowercase and strip the email before the lookup, the same way registration stores it
- Do not enforce the 8-character minimum on login: the seeded demo password `demo123` is 7 characters and must still work
- Use one generic message for an unknown email and a wrong password: "Invalid email or password." Never reveal which one was wrong
- Empty email or password shows "Please enter your email and password."
- Call `session.clear()` before setting the session on login (prevents session fixation)
- Store only `user_id` and `user_name` in the session, never the password hash
- On error, re-render `login.html` with `error` and `email` and status 401 (400 for empty fields); never send the password back
- On success, use `redirect(url_for("profile"))` (Post/Redirect/Get)
- Do not build the profile page or an auth-required decorator here; those belong to Step 4
- Always close DB connections (`try/finally`), following the pattern in `db.py`

## Definition of done
- [ ] `GET /login` shows the form, and the "Account created" flash still appears after registering
- [ ] Signing in as `demo@spendly.com` / `demo123` redirects to `/profile`
- [ ] Signing in with a newly registered account works, including when the email is typed with capitals (`Test@Example.com`)
- [ ] A wrong password shows "Invalid email or password." and keeps the email in the field, with the password field empty
- [ ] An unknown email shows the same "Invalid email or password." message
- [ ] Submitting with empty fields shows an error and does not sign in
- [ ] After signing in, the navbar shows the user's name and a "Sign out" link instead of "Sign in" / "Get started"
- [ ] Visiting `/login` while signed in redirects to `/profile`
- [ ] Clicking "Sign out" redirects to `/`, shows "You have been signed out." and the navbar shows "Sign in" / "Get started" again
- [ ] Visiting `/logout` when not signed in does not crash
- [ ] The session cookie does not contain the password or its hash
- [ ] Refreshing `/profile` after login does not submit the form again
- [ ] The app starts without errors and existing routes (`/`, `/register`, `/terms`, `/privacy`) still work
