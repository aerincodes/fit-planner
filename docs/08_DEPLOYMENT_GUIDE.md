# Deployment Guide

Dashboards and button names on hosting sites change often. Treat these steps as the general flow and check each provider's current documentation if a label differs.

## 0. Prepare the project (all platforms)

1. Make sure these files exist: `requirements.txt`, `Procfile` (`web: gunicorn app:app`), `app.py` exposing `app`.
2. Generate a strong secret key:
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
3. Push the project to a **GitHub** repository (`database.db`, `venv/` and `.env` are ignored by `.gitignore`).
4. Environment variables you will set on the host:

| Name | Value |
|---|---|
| `SECRET_KEY` | the random string from step 2 |
| `COOKIE_SECURE` | `1` (host serves HTTPS) |
| `DATABASE_URL` | optional - a PostgreSQL URL; otherwise SQLite is used |

5. **Data persistence warning:** SQLite stores data in a file. On hosts with an *ephemeral* disk (many free tiers) the file is erased on each redeploy/restart. Use a persistent disk/volume or PostgreSQL for real users.

---

## 1. Render (https://render.com)

1. Sign in with GitHub and choose **New -> Web Service**; select your repository.
2. Settings:
   - **Runtime:** Python 3
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `gunicorn app:app`
3. Under **Environment**, add `SECRET_KEY` and `COOKIE_SECURE=1`. Optionally set `PYTHON_VERSION` (for example `3.12.3`) if the default version is not supported.
4. **Database choices**
   - *Quick demo:* leave SQLite (data resets on redeploy for free instances).
   - *Persistent SQLite:* on a paid instance add a **Disk** (e.g. mount path `/var/data`) and set `DATABASE_URL=sqlite:////var/data/database.db`.
   - *Recommended:* create a **Render PostgreSQL** database, copy its *Internal Database URL* into `DATABASE_URL`, and add `psycopg2-binary` to `requirements.txt`.
5. Click **Create Web Service**. After the build, open the `onrender.com` URL.
6. Every `git push` to the branch redeploys automatically.

Notes: free web services may sleep after inactivity, so the first request can be slow.

---

## 2. PythonAnywhere (https://www.pythonanywhere.com)

PythonAnywhere keeps files on a persistent disk, so SQLite works well.

1. Create an account and open a **Bash console**.
2. Get the code:
   ```bash
   git clone https://github.com/<your-user>/fitplanner.git
   cd fitplanner
   mkvirtualenv fitenv --python=python3.10     # use a version offered by the site
   pip install -r requirements.txt
   ```
   (Or upload a zip in the **Files** tab and unzip it.)
3. Open the **Web** tab -> **Add a new web app** -> **Manual configuration** -> choose a Python version matching your virtualenv.
4. In the Web tab set:
   - **Source code:** `/home/<user>/fitplanner`
   - **Virtualenv:** `/home/<user>/.virtualenvs/fitenv`
5. Click the **WSGI configuration file** link and replace its contents with:
   ```python
   import os, sys
   path = "/home/<user>/fitplanner"
   if path not in sys.path:
       sys.path.insert(0, path)
   os.environ["SECRET_KEY"] = "paste-your-long-random-key"
   os.environ["COOKIE_SECURE"] = "1"
   from app import app as application
   ```
6. In the Web tab, add **Static files** mapping: URL `/static/` -> directory `/home/<user>/fitplanner/static`.
7. Press **Reload**. Your site is at `<user>.pythonanywhere.com` (HTTPS is provided).
8. After updating code: `git pull` in a console, then press **Reload**.

Notes: free accounts have outbound internet limits (not an issue here because assets are bundled) and the app must be reloaded/renewed periodically as the site requires.

---

## 3. Railway (https://railway.com)

1. Sign in with GitHub, choose **New Project -> Deploy from GitHub repo**, select the repository.
2. Railway detects Python from `requirements.txt` and uses the `Procfile` (`gunicorn app:app`). If it does not, set the start command to `gunicorn app:app --bind 0.0.0.0:$PORT` in the service settings.
3. Open **Variables** and add `SECRET_KEY` and `COOKIE_SECURE=1`.
4. Open **Settings -> Networking -> Generate Domain** to get a public URL.
5. **Persistence:**
   - Add a **Volume** to the service, mount at e.g. `/data`, and set `DATABASE_URL=sqlite:////data/database.db`; **or**
   - Add the **PostgreSQL** plugin/database, reference its connection URL as `DATABASE_URL`, and add `psycopg2-binary` to `requirements.txt`.
6. Each push to the connected branch triggers a redeploy; view build and runtime logs in the **Deployments** tab.

---

## 4. Production checklist

- [ ] `SECRET_KEY` set to a long random value (not the development default)
- [ ] `FLASK_DEBUG` not set (never run debug on a public site)
- [ ] HTTPS enabled and `COOKIE_SECURE=1`
- [ ] Persistent database (volume or PostgreSQL) and regular backups
- [ ] `requirements.txt` up to date
- [ ] Disclaimer visible (already in footer and About page)
- [ ] Test: register, generate a plan, download PDF, log progress, logout

## 5. Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Dependency missing from `requirements.txt`; reinstall. |
| 500 error after deploy | Read the host's logs; usually a missing environment variable or database path. |
| Data disappears | Ephemeral disk - use a volume or PostgreSQL. |
| CSS/JS not loading on PythonAnywhere | Add the `/static/` mapping in the Web tab. |
| "CSRF token missing or expired" | `SECRET_KEY` changes between workers/restarts; set one fixed value. |
| Cannot log in on HTTPS site | Ensure the site really uses HTTPS if `COOKIE_SECURE=1`. |
