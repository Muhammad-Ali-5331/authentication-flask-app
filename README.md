# Authentication Flask App

A Flask web app demonstrating a complete user authentication system — registration, login, session management, route protection, and file download — built with Flask-Login and Werkzeug password hashing.

---

## Features

- User registration with duplicate email detection
- Passwords hashed with `pbkdf2:sha256` (via Werkzeug) — never stored in plaintext
- Login with `flask_login.login_user()` and persistent session management
- Protected routes via `@login_required` decorator
- Flash messages for errors (duplicate email, wrong password, unregistered email)
- Secure file download from a protected static directory
- Logout clears the session and redirects to home

---

## How It Works

```
/register  →  hash password → save to DB → login_user() → /secrets
/login     →  check_password_hash() → login_user() → /secrets
/secrets   →  @login_required (redirects to login if not authenticated)
/logout    →  logout_user() → /
/download  →  send_from_directory("static/files", "cheat_sheet.pdf")
```

---

## Pages

| Route | Method | Auth Required | Purpose |
|---|---|---|---|
| `/` | GET | No | Homepage — shows logged-in state |
| `/register` | GET, POST | No | Registration form |
| `/login` | GET, POST | No | Login form |
| `/secrets` | GET | ✅ Yes | Protected page |
| `/logout` | GET | ✅ Yes | Clears session, redirects home |
| `/download` | GET | No | Serves `cheat_sheet.pdf` from `static/files/` |

---

## Data Model

```python
class User(UserMixin, db.Model):
    id       # Integer, primary key
    email    # String(100), unique
    password # String(100) — stored as pbkdf2:sha256 hash
    name     # String(1000)
```

`UserMixin` provides the `is_authenticated`, `is_active`, `is_anonymous`, and `get_id()` methods required by Flask-Login.

---

## Project Structure

```
authentication-flask-app/
├── server.py
├── static/
│   └── files/
│       └── cheat_sheet.pdf   ← file served by /download
└── templates/
    ├── base.html
    ├── index.html
    ├── register.html
    ├── login.html
    └── secrets.html
```

---

## Setup

### 1. Clone & install

```bash
git clone https://github.com/Muhammad-Ali-5331/authentication-flask-app.git
cd authentication-flask-app
pip install flask flask-sqlalchemy flask-login werkzeug
```

### 2. Create the database

The `db.create_all()` call is commented out in `server.py`. Uncomment it once, run the app, then comment it out again — or create the DB from a Python shell:

```bash
python -c "from server import app, db; app.app_context().__enter__(); db.create_all()"
```

This creates `users.db` in the `instance/` folder.

### 3. Run

```bash
python server.py
```

App runs at `http://localhost:5000`.

---

## Notes

- **`SECRET_KEY`** is set to `'any-secret-key-you-choose'` — replace it with a real random key before deploying:
  ```bash
  python -c "import secrets; print(secrets.token_hex())"
  ```
- **`/download` is unprotected** — anyone can download `cheat_sheet.pdf` without logging in. Add `@login_required` if the file should be gated behind authentication.
- **`cheat_sheet.pdf`** must be placed in `static/files/` manually — the `static/` folder is empty in the repo.
- **Flash messages** require `{{ get_flashed_messages() }}` in the template to display — verify your `base.html` renders them.
