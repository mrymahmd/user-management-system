# User Management System

Flask + SQLAlchemy + SQLite application for registration, authentication, profiles, role-based admin control, and password reset.

## Features

- **Registration** — name, email, username, department, password + confirmation. New accounts always receive the `user` role (visitors cannot self-promote to admin).
- **Authentication** — bcrypt password hashes, Flask-Login sessions, logout via CSRF-protected POST.
- **Profiles** — signed-in users can update name, email, department, and password (current password required to change it).
- **Departments** — every user belongs to a department. Users see colleagues on **My department**; admins can group and filter all users by department.
- **RBAC** — `admin` and `user`. `/admin/*` returns HTTP 403 for non-admins.
- **Admin dashboard** — list and search users, filter by department, change roles, activate/deactivate (soft-delete), permanently delete. Admins cannot deactivate or delete themselves.
- **Password reset** — time-limited token. If no mail service is configured, the reset link is printed to the console/log.
- **Validation & security** — server-side WTForms checks, ORM-only queries, Flask-WTF CSRF, login lockout after repeated failures.

## Setup

Requires **Python 3.10+**.

```powershell
cd user-managemnet-system
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

On macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Generate a secret key and put it in `.env`:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

```
SECRET_KEY=<paste-the-value-here>
```

The SQLite file `users.db` is created automatically on first run (`db.create_all()`). You can also initialize it explicitly:

```powershell
python init_db.py
```

Create the default admin (once):

```powershell
python seed.py
```

Run the app:

```powershell
python app.py
```

Then open http://127.0.0.1:5000

Production-style run (Linux/macOS):

```bash
FLASK_ENV=production gunicorn -w 2 -b 127.0.0.1:8000 app:app
```

## Default admin

Created by `python seed.py` if no matching account exists:

| Field    | Value             |
|----------|-------------------|
| Username | `admin`           |
| Email    | `admin@example.com` |
| Password | `ChangeMe!Admin1` |
| Role     | `admin`           |

Change this password from **Profile** immediately after the first login.

## Email / password reset

Reset tokens are signed with `SECRET_KEY` and expire after `RESET_TOKEN_SECONDS` (default 3600).

`utils/email.py` is the single delivery hook:

1. **Default** (`MAIL_ENABLED=False`) — prints the message (including the reset URL) to stdout and the application log.
2. **Flask-Mail** — `pip install Flask-Mail`, set `MAIL_ENABLED=True` and the `MAIL_*` variables in `.env`. If Flask-Mail is initialized, it is used automatically.
3. **SMTP fallback** — with `MAIL_ENABLED=True` and no Flask-Mail, stdlib `smtplib` uses the same `MAIL_*` settings.
4. **EmailJS** — browser-side; keep `send_email()` as the server-side path or call EmailJS from a template.

## Project layout

```
app.py            # factory, security headers, error handlers
config.py         # env-based config (SECRET_KEY, mail placeholders)
models.py         # User model, bcrypt helpers, reset tokens
forms.py          # WTForms + server-side validation
auth.py           # register, login, logout, password reset
profile.py        # profile view/edit
admin.py          # admin user management
main.py           # dashboard
decorators.py     # admin_required
seed.py           # default admin
init_db.py        # create tables
extensions.py     # db, bcrypt, login, csrf
utils/email.py    # mail delivery (console / SMTP / Flask-Mail)
templates/        # Jinja2 + Bootstrap 5
static/css/       # light custom styles
```

## Security notes

| Protection | Why |
|------------|-----|
| **bcrypt hashes** | Passwords are never stored in plaintext. A leaked database does not yield usable passwords. |
| **Flask-Login sessions** | Server-side session cookie identifies the user; `SECRET_KEY` signs the cookie. |
| **CSRF (Flask-WTF)** | State-changing POST forms include a per-session token so other sites cannot submit actions as the signed-in user. Logout is POST for the same reason. |
| **SQLAlchemy ORM** | Queries are parameterized. User input is not concatenated into SQL, which blocks classic SQL injection. |
| **Server-side validation** | Email format, unique email/username, password length and confirmation, and username charset are enforced in WTForms even if the browser is bypassed. |
| **Login lockout** | After `MAX_LOGIN_ATTEMPTS` (default 5) failures, the account is locked for `LOCKOUT_MINUTES` (default 15), slowing password guessing. |
| **RBAC** | Admin views use `@login_required` + `@admin_required` and return 403 for other roles. Signup always assigns `user`. |
| **Soft-delete** | `is_active=False` blocks login and ends existing sessions on the next request. |
| **Password reset tokens** | `itsdangerous` timed serializer; expired or tampered tokens are rejected. The forgot-password page does not reveal whether an email exists. |
| **Open-redirect guard** | The post-login `next` parameter must be a relative path. |
| **Cookie flags** | HttpOnly and SameSite=Lax by default; Secure cookies in production. |
| **Security headers** | `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`. |

This is a teaching/demo app. For a public deployment also use HTTPS, a stronger `SECRET_KEY`, a production WSGI server, and a real mail provider. SQLite is fine for a single instance; use PostgreSQL (or similar) if you need concurrent writers at scale.

## Role model

- **user** — dashboard + own profile.
- **admin** — everything a user can do, plus `/admin/users`.

Promote or demote accounts from the admin dashboard (or by creating the first admin with `seed.py`).

## Contributors

- [Richard Justice Doe](https://github.com/Richard-Justice-Doe) — author

## Stored XSS & Safe Rendering Verification (Member 3)

- Tested **Stored XSS** using the **Full name** field in a local environment.
- Verified that user input is stored and rendered as escaped plain text (`Safe Rendering`) without executing scripts, relying on Jinja2 auto-escaping without `| safe` or `Markup()` on user-controlled fields.
- Restored test data (`Administrator`) after verification.