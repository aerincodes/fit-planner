# Code Explanation

This document explains every file, then walks through the important blocks in the order they appear in the
code. Section numbers (`# 1.`, `# 2.` ...) match the numbered comments inside each Python file.

---

## 1. `app.py` - the heart of the application

### 1.1 Imports
- `Flask, render_template, redirect, url_for, flash, request, abort, send_file` - core Flask tools.
  `render_template` fills HTML templates, `redirect/url_for` move the browser to another route, `flash`
  stores one-time messages, `abort(404)` stops with an error page, `send_file` returns the PDF download.
- `Flask-SQLAlchemy` (`SQLAlchemy`) - lets us use Python classes instead of raw SQL.
- `Flask-Login` (`LoginManager, login_user, logout_user, login_required, current_user, UserMixin`) - keeps users logged in with a session cookie.
- `Flask-WTF` (`FlaskForm, CSRFProtect`) and `wtforms` fields/validators - form handling, validation, CSRF tokens.
- `werkzeug.security` - `generate_password_hash` / `check_password_hash` for safe passwords.
- `utils.workout_generator.generate_full_plan` and `utils.pdf_export.build_plan_pdf` - our own modules.

### 1.2 Section 1 - App configuration
| Code | Meaning |
|---|---|
| `app = Flask(__name__)` | Creates the application object. |
| `SECRET_KEY` from `os.environ` | Key that signs session cookies and CSRF tokens. Read from the environment so it is never hard-coded in production; a dev-only fallback exists. |
| `db_url = os.environ.get("DATABASE_URL", "sqlite:///...database.db")` | Uses SQLite next to `app.py` unless a different database is configured. |
| `postgres://` replace | Some hosts give the old prefix; SQLAlchemy needs `postgresql://`. |
| `SQLALCHEMY_TRACK_MODIFICATIONS = False` | Turns off an unneeded feature that wastes memory. |
| `SESSION_COOKIE_HTTPONLY/SAMESITE/SECURE` | JavaScript cannot read the cookie; cookie not sent on cross-site requests; `Secure` only over HTTPS. |
| `db = SQLAlchemy(app)` | The database handle. |
| `csrf = CSRFProtect(app)` | Rejects any POST without a valid token (HTTP 400). |
| `login_manager.login_view = "login"` | Anonymous users who open a protected page are sent to `/login`. |

### 1.3 Section 2 - Database models
Each class becomes a table. Each `db.Column` becomes a column.

- **`User` (`users`)**: `id`, `name`, `email` (unique, indexed), `password_hash`, `created_at`.
  `UserMixin` adds the properties Flask-Login needs (`is_authenticated` etc.).
  `set_password()` stores only a hash; `check_password()` compares safely.
  The `history` and `progress` relationships use `cascade="all, delete-orphan"` so deleting a user removes their data.
- **`WorkoutHistory` (`workout_history`)**: the required columns `id, user_id, goal, bmi, workout_plan, diet_plan, created_at`,
  plus two extra columns, `health_tips` and `inputs`, so a saved plan can be shown again exactly. The plan, diet, tips and inputs are
  stored as **JSON text** (`json.dumps`). The `data()` method reverses this with `json.loads` and rebuilds the dictionary the templates need.
- **`ProgressLog` (`progress_log`)**: weekly check-ins (`weight_kg`, `workouts_done`, `note`) used by the progress tracker.
- **`load_user`**: Flask-Login calls it on every request with the id stored in the session and expects a `User` back.

### 1.4 Section 3 - Forms
- **`RegisterForm`**: `Length(8,128)` password, `EqualTo` confirmation, `Email()` validator (needs `email-validator`).
  `validate_email` rejects duplicates; `validate_password` demands at least one letter and one number.
  WTForms automatically runs any method named `validate_<fieldname>`.
- **`LoginForm`**: email, password, remember-me.
- **`MultiCheckboxField`**: turns a multi-select into checkboxes (used for equipment).
- **`WorkoutForm`**: all fields from the specification. `NumberRange` limits (age 14-80, height 120-230 cm, weight 30-250 kg) stop absurd values.
  `days_per_week` is a `SelectField` with string values, converted with `int()` later.
- **`ProgressForm`, `ProfileForm`, `PasswordForm`**: small forms for the dashboard and profile page.

### 1.5 Section 4 - Helpers
- `safe_next_url`: after login we may redirect to `?next=...`. We accept only a path on our own site
  (no scheme, no host, not starting with `//`) - this blocks **open-redirect** attacks.
- `get_owned_record_or_404`: loads a saved plan and returns **404 unless it belongs to the logged-in user**.
  This prevents one user from reading another user's plan by guessing the id (an IDOR vulnerability).
- `inject_globals` (context processor): supplies `now_year` to the footer.

### 1.6 Sections 5-7 - Routes
| Route | Methods | What it does |
|---|---|---|
| `/` | GET | Home page. |
| `/about` | GET | About page. |
| `/register` | GET, POST | Validates the form, creates `User`, hashes the password, commits, redirects to login. |
| `/login` | GET, POST | Finds user by lower-cased email, checks password, `login_user()`, redirects to `next` or dashboard. The same error message is used for "no such user" and "wrong password" so attackers cannot discover which emails exist. |
| `/logout` | POST | `logout_user()`; POST-only so a malicious image tag cannot log you out. |
| `/dashboard` | GET | Loads history and progress logs; computes `week_pct` (workouts done / planned) and weight change; passes chart data. |
| `/progress` | POST | Saves a `ProgressLog` row. |
| `/workout` | GET, POST | On GET pre-fills the form from the user's last plan. On a valid POST builds a `profile` dictionary, calls `generate_full_plan(profile)`, saves a `WorkoutHistory` row, redirects to the result page. |
| `/result/<id>` | GET | Shows one saved plan. |
| `/history` | GET | Lists all plans, newest first. |
| `/history/<id>/delete` | POST | Deletes an owned plan. |
| `/download/<id>` | GET | Builds the PDF in memory and returns it with `send_file(..., as_attachment=True)`. |
| `/profile` | GET, POST | Two forms on one page distinguished by prefixes (`n-`, `p-`) and by which submit button was pressed. |

The **Post/Redirect/Get** pattern is used after every successful POST, so refreshing the page never re-submits the form.

### 1.7 Section 8 - Error handlers and start-up
`@app.errorhandler(404/500)` render a friendly `error.html`. `db.create_all()` inside `app.app_context()` creates missing tables.
`app.run(...)` only runs when the file is executed directly; production servers import `app` instead (`gunicorn app:app`).

---

## 2. `utils/workout_generator.py` - the rule-based engine

No machine learning is used. All decisions are lookup tables and IF/ELSE rules.

1. **Constants** - `ALL_EQUIPMENT`, `WEEKDAYS`, `SCHEDULE_PATTERNS` (which weekdays are training days: 3 days -> Mon/Wed/Fri), `INJURY_KEYWORDS` (word -> body area), `MEDICAL_KEYWORDS`.
2. **`EXERCISES`** - the exercise library (70+ entries). Each tuple is `(name, category, equipment_options, avoid_if_injured, priority)`.
   Equipment uses *any-of* logic; an empty list means bodyweight. Lower priority number = chosen first (compound lifts before isolation).
3. **`LIFT_CHAINS`** - for the big lifts, a fallback chain such as `Barbell Back Squat -> Leg Press -> Goblet Squat -> Bodyweight Squat`, so a home user still gets a squat pattern.
4. **`DAY_TYPES`** - templates of *what to train*, e.g. `push = 5 push exercises`, `sq = squat lift + 2 leg + 1 core`.
5. **`GOAL_SPLITS`** - for each goal and 2-6 days, the ordered list of day templates:
   - Weight loss: full-body A/B/C + HIIT + steady cardio.
   - Muscle gain: Push/Pull/Legs (6 days = PPL twice).
   - Strength: Squat, Bench, Deadlift, Overhead Press days.
   - General fitness: full body + moderate cardio + mobility.
6. **`calculate_bmi`** = weight / (height in metres)^2. **`bmi_category`** uses WHO bands (<18.5, <25, <30, else).
7. **`estimate_calories`** - Mifflin-St Jeor: `10*w + 6.25*h - 5*age + 5` (male) or `- 161` (female), `-78` midpoint for "other";
   multiplied by an activity factor from training days; then +300 (muscle gain), +150 (strength), -450 (weight loss) or 0.
   A safety floor (1500 male / 1200 female) and "no deficit if underweight" protect the user.
8. **`detect_injuries`** - scans the text for keywords; returns the body areas and a medical flag.
9. **`pick_exercises`** - filters by category, available equipment and injury safety, sorts by priority, and rotates the list by `offset` so a repeated day (e.g. PPL twice) is not identical.
10. **`get_scheme`** - table of (sets, reps, rest) by style and level. Beginners: fewer sets, longer rest. Strength style: 3-5 reps. HIIT: work/rest seconds.
11. **`build_day`** - fills each slot, formats sets/reps by category, replaces HIIT with steady cardio if a medical condition is mentioned, and tops up an almost-empty day with safe moves.
12. **`build_weekly_plan`** - lays out 7 days; training days follow `SCHEDULE_PATTERNS`, others become rest days.
13. **`build_diet`** - calories, protein (1.4-1.8 g/kg), fat 25 % of calories, carbs = remainder; sample meals for vegetarian or non-vegetarian; goal-specific tips.
14. **`build_health_tips`** - tips from BMI category, level, location, goal, age, injuries.
15. **`generate_full_plan`** - the single entry point called by `app.py`; returns one dictionary: `bmi, bmi_category, goal_label, plan, progression, diet, tips`.

---

## 3. `utils/pdf_export.py`
- Uses ReportLab **Platypus** (flowables: `Paragraph`, `Table`, `Spacer`, `KeepTogether`).
- `_styles()` defines text styles; `_table()` returns a striped table; `_footer()` draws the page number and disclaimer on every page.
- `build_plan_pdf()` writes into a `BytesIO` buffer (no temp files) in this order: title, summary table, one block per weekday, progression, diet table, tips.
- `escape()` makes user text safe inside ReportLab's mini-markup.

---

## 4. Templates (`templates/`)
Jinja2 templates. `{% extends "base.html" %}` inherits the layout; `{% block content %}` is the page body.

| File | Purpose |
|---|---|
| `base.html` | Navbar (changes for logged-in users), theme-flash-prevention script, flash messages, footer, script loading. Logout is a POST form with a CSRF token. |
| `_macros.html` | `field()` and `select()` macros that render a label, icon, input and error messages consistently. |
| `index.html` | Hero, animated counters, feature cards, goals, steps, call to action. |
| `register.html`, `login.html` | Split glass cards with illustration. |
| `dashboard.html` | Stat cards, weekly strip, progress bars, progress form, Chart.js canvas, check-in table. |
| `workout_form.html` | Four-step form; equipment hidden for gym; BMI preview. |
| `result.html` | BMI gauge, macro bars, tabs (Workout accordion, Diet, Tips, Progression), PDF/print buttons. |
| `history.html` | Cards for each plan with View / PDF / Delete. |
| `profile.html` | Avatar, stats, edit name, change password. |
| `about.html` | Project description, tech badges, disclaimer. |
| `error.html` | 404 / 500 page. |

Jinja concepts used: `{{ variable }}` (auto-escaped, which prevents XSS), `{% for %}`, `{% if %}`, filters (`|title`, `|tojson`, `|round`), `url_for()` for URLs.

## 5. `static/css/style.css`
1. **Design tokens** - CSS variables for colours, gradients, glass background; `[data-bs-theme="dark"]` overrides them.
2. **Glassmorphism** - `.glass` uses semi-transparent background, `backdrop-filter: blur()`, soft border and shadow.
3. **Animations** - `.reveal` (fade-up on scroll), `.hover-lift`, `.float`, `.pulse`, with `prefers-reduced-motion` respected.
4. **Components** - hero, navbar, buttons, forms, progress bars, BMI gauge, week strip, accordion, tips.
5. **Print rules** - hides navigation and shows every tab when printing.

## 6. `static/js/main.js`
Wrapped in an IIFE (so no global variables leak). Parts: theme toggle with `localStorage`; `IntersectionObserver` for scroll reveal; number counters with `requestAnimationFrame`;
progress-bar animation; gym/home equipment toggle; live BMI preview; Chart.js weight chart (redrawn on theme change); confirm-before-delete.

## 7. Other files
- `requirements.txt` - pinned library versions.
- `Procfile` - `web: gunicorn app:app` for Render/Railway.
- `.gitignore` - keeps `database.db`, `venv`, `.env` out of Git.
- `static/images/hero.svg`, `auth.svg` - original vector illustrations (dumbbell, kettlebell, heartbeat, barbell).

## 8. Request lifecycle (what happens when you press "Generate my plan")
1. Browser POSTs the form with a CSRF token to `/workout`.
2. `CSRFProtect` verifies the token; `login_required` verifies the session.
3. `WorkoutForm.validate_on_submit()` checks every field.
4. `app.py` builds the `profile` dictionary and calls `generate_full_plan()`.
5. The result is serialised to JSON and saved in `workout_history`.
6. The server redirects to `/result/<id>`; the browser GETs it; `record.data()` rebuilds the dictionary; `result.html` renders it.
