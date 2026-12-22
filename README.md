# Nexa Login & Registration

A complete Flask authentication application using PostgreSQL, SQLAlchemy, Flask-Login, Flask-WTF CSRF protection, Werkzeug password hashing, Bootstrap 5, and responsive custom CSS.

## Requirements

- Anaconda/Conda with Python 3.12
- PostgreSQL server running locally

The verified local PostgreSQL endpoint for this project is `localhost:5432`. Port 6432 did not respond; 5433 is another local PostgreSQL cluster and is not used by this application.

## Setup and run

From this project directory in Anaconda PowerShell Prompt:

```powershell
conda env create -f environment.yml
conda activate login_registration_env
```

If the environment already exists, install/update packages with:

```powershell
conda activate login_registration_env
python -m pip install -r requirements.txt
```

Create the PostgreSQL database (the command uses the local `postgres` password configured in `.env`):

```powershell
$env:PGPASSWORD='0000'
& 'C:\Program Files\PostgreSQL\19\bin\psql.exe' -h localhost -p 5432 -U postgres -d postgres -f database_setup.sql
```

The Flask application also calls `db.create_all()` at startup, so the `users` table is created automatically when the database exists.

Start the server:

```powershell
conda activate login_registration_env
python app.py
```

Open http://127.0.0.1:5000.

## Verification query

```sql
SELECT id, full_name, email, created_at, updated_at FROM users ORDER BY id;
```

Password hashes are intentionally excluded from the normal inspection query and are never sent to templates.

## Security notes

Passwords are hashed with Werkzeug and never stored in plaintext. Forms use Flask-WTF CSRF tokens; SQLAlchemy ORM queries are parameterized; the dashboard requires Flask-Login; cookies are HTTP-only and SameSite=Lax; login `next` redirects are host-validated. Set `SESSION_COOKIE_SECURE=true` behind HTTPS in production, replace `SECRET_KEY`, use a least-privilege database role, and run behind a production WSGI server.

Forgot-password does not pretend to send mail: it shows a configuration notice until SMTP settings are supplied in `.env`. A real reset workflow should only be enabled with signed, expiring tokens and a configured mail provider.

## Tests

`tests/test_app.py` exercises page access, registration, PostgreSQL persistence, duplicate-email rejection, password hashing, login/logout, protected dashboard access, invalid credentials, CSRF, and password validation. Run it with:

```powershell
python -m unittest discover -s tests -v
```
