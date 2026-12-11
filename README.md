# C Quest — C Programming Gamification

Responsive Django app: student accounts, admin question management, submissions, points, badges, leaderboard, and a basic installable PWA shell.

## What it does
- Student registration/login.
- Progress and points saved in a server database against each account, so students can sign in on another phone/computer and keep progress.
- Admin adds/edits questions and badge thresholds at `/django-admin/`.
- Students submit answers; correct answers award points once and unlock badges.
- Mobile-responsive UI. On a phone, use the browser menu → Add to Home Screen.

**Important limitation:** this starter compares text/output answers exactly (ignoring outer whitespace). It does not compile or run C programs. Do not run submitted C code directly on the web server; that needs a separately isolated code-execution sandbox.

## Run on Windows
1. Install Python 3.11+.
2. Extract ZIP, open its folder in VS Code/terminal.
3. Run:
   ```powershell
   py -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   py manage.py migrate
   py manage.py createsuperuser
   py manage.py runserver
   ```
4. Visit `http://127.0.0.1:8000`. Admin: `http://127.0.0.1:8000/django-admin/`.
5. Add Questions and Badges in admin. Example badge thresholds: Starter 20, Problem Solver 50, C Master 100.

## Deploy using Render + PostgreSQL
1. Push this folder to a GitHub repository.
2. Create a PostgreSQL database on Render and a Web Service connected to that repo.
3. Build command: `./build.sh`
4. Start command: `gunicorn config.wsgi:application`
5. Set environment variables:
   - `DATABASE_URL`: Render PostgreSQL Internal Database URL
   - `SECRET_KEY`: long random secret
   - `DEBUG`: `False`
   - `ALLOWED_HOSTS`: your-service.onrender.com
6. Deploy. In Render Shell run `python manage.py createsuperuser`.
7. Sign in to `/django-admin/` and create your questions and badges.

Check Render's current pricing and database retention before launch. For a real public launch, keep `DEBUG=False`, use a strong secret, HTTPS, and regular database backups.
