import json
import os
from datetime import datetime
from urllib.parse import urlparse

from flask import (Flask, abort, flash, redirect, render_template, request,
                   send_file, url_for)
from flask_login import (LoginManager, UserMixin, current_user, login_required,
                         login_user, logout_user)
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect, FlaskForm
from werkzeug.security import check_password_hash, generate_password_hash
from wtforms import (BooleanField, FloatField, IntegerField, PasswordField,
                     SelectField, SelectMultipleField, StringField,
                     SubmitField, TextAreaField, widgets)
from wtforms.validators import (DataRequired, Email, EqualTo, Length,
                                NumberRange, Optional, ValidationError)

from utils.pdf_export import build_plan_pdf
from utils.workout_generator import generate_full_plan

# ---------------------------------------------------------------------------
# 1. APP CONFIGURATION
# ---------------------------------------------------------------------------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)

# SECRET_KEY signs session cookies and CSRF tokens. SET IT in production
# (environment variable). The fallback below is only for local development.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")

# Database: SQLite file next to app.py by default; DATABASE_URL overrides it.
db_url = os.environ.get("DATABASE_URL", "sqlite:///" + os.path.join(BASE_DIR, "database.db"))
if db_url.startswith("postgres://"):            # some hosts still use the old prefix
    db_url = db_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Safer cookies. SECURE only when you serve over HTTPS (set COOKIE_SECURE=1).
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("COOKIE_SECURE") == "1"

db = SQLAlchemy(app)              # database object
csrf = CSRFProtect(app)           # protects every POST form against CSRF
login_manager = LoginManager(app)  # handles user sessions
login_manager.login_view = "login"  # where to send anonymous users
login_manager.login_message_category = "warning"


# ---------------------------------------------------------------------------
# 2. DATABASE MODELS
# ---------------------------------------------------------------------------
class User(UserMixin, db.Model):
    """Table `users`: one row per registered account."""
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)   # never the plain password
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    history = db.relationship("WorkoutHistory", backref="user", lazy=True,
                              cascade="all, delete-orphan")
    progress = db.relationship("ProgressLog", backref="user", lazy=True,
                               cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class WorkoutHistory(db.Model):
    """
    Table `workout_history`: every generated plan is saved here.
    workout_plan / diet_plan / health_tips / inputs are stored as JSON text.
    """
    __tablename__ = "workout_history"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    goal = db.Column(db.String(30), nullable=False)
    bmi = db.Column(db.Float, nullable=False)
    workout_plan = db.Column(db.Text, nullable=False)    # JSON
    diet_plan = db.Column(db.Text, nullable=False)       # JSON
    health_tips = db.Column(db.Text, default="[]")       # JSON (extra column)
    inputs = db.Column(db.Text, default="{}")            # JSON (extra column)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def data(self):
        """Rebuild the full result dictionary from the stored JSON."""
        inputs = json.loads(self.inputs or "{}")
        from utils.workout_generator import (GOAL_LABELS, bmi_category,
                                             progression_plan)
        return {
            "inputs": inputs,
            "bmi": self.bmi,
            "bmi_category": bmi_category(self.bmi),
            "goal_label": GOAL_LABELS.get(self.goal, self.goal),
            "plan": json.loads(self.workout_plan),
            "diet": json.loads(self.diet_plan),
            "tips": json.loads(self.health_tips or "[]"),
            "progression": progression_plan(self.goal),
        }


class ProgressLog(db.Model):
    """Table `progress_log`: weekly check-ins used by the progress tracker."""
    __tablename__ = "progress_log"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    weight_kg = db.Column(db.Float, nullable=False)
    workouts_done = db.Column(db.Integer, default=0)
    note = db.Column(db.String(200), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


@login_manager.user_loader
def load_user(user_id):
    """Flask-Login calls this to turn the id stored in the session into a User."""
    return db.session.get(User, int(user_id))


# ---------------------------------------------------------------------------
# 3. FORMS (Flask-WTF) - validation happens on the server
# ---------------------------------------------------------------------------
class RegisterForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(2, 80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(8, 128)])
    confirm = PasswordField("Confirm password",
                            validators=[DataRequired(), EqualTo("password", "Passwords must match.")])
    submit = SubmitField("Create account")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.strip().lower()).first():
            raise ValidationError("This email is already registered.")

    def validate_password(self, field):
        """Require at least one letter and one number."""
        pw = field.data or ""
        if not (any(c.isalpha() for c in pw) and any(c.isdigit() for c in pw)):
            raise ValidationError("Use at least one letter and one number.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Log in")


class MultiCheckboxField(SelectMultipleField):
    """A list of checkboxes (instead of a <select multiple>)."""
    widget = widgets.ListWidget(prefix_label=False)
    option_widget = widgets.CheckboxInput()


class WorkoutForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(2, 80)])
    age = IntegerField("Age", validators=[DataRequired(), NumberRange(14, 80, "Age must be 14-80.")])
    gender = SelectField("Gender", choices=[("male", "Male"), ("female", "Female"), ("other", "Other")])
    height_cm = FloatField("Height (cm)", validators=[DataRequired(), NumberRange(120, 230, "Height must be 120-230 cm.")])
    weight_kg = FloatField("Weight (kg)", validators=[DataRequired(), NumberRange(30, 250, "Weight must be 30-250 kg.")])
    goal = SelectField("Fitness goal", choices=[
        ("weight_loss", "Weight Loss"), ("muscle_gain", "Muscle Gain"),
        ("strength", "Strength Building"), ("general_fitness", "General Fitness")])
    level = SelectField("Fitness level", choices=[
        ("beginner", "Beginner"), ("intermediate", "Intermediate"), ("advanced", "Advanced")])
    location = SelectField("Workout location", choices=[("home", "Home"), ("gym", "Gym")])
    equipment = MultiCheckboxField("Available equipment", choices=[
        ("dumbbells", "Dumbbells"), ("barbell", "Barbell, plates & bench"),
        ("bands", "Resistance bands"),
        ("pullup_bar", "Pull-up bar"), ("kettlebell", "Kettlebell"),
        ("machines", "Machines / cables")])
    days_per_week = SelectField("Workout days per week",
                                choices=[(str(n), f"{n} days") for n in range(2, 7)],
                                default="3")
    diet = SelectField("Dietary preference", choices=[
        ("vegetarian", "Vegetarian"), ("non_vegetarian", "Non-Vegetarian")])
    injury = TextAreaField("Any injury or medical condition?",
                           validators=[Optional(), Length(max=300)])
    submit = SubmitField("Generate my plan")


class ProgressForm(FlaskForm):
    weight_kg = FloatField("Current weight (kg)", validators=[DataRequired(), NumberRange(30, 250)])
    workouts_done = IntegerField("Workouts completed this week", validators=[NumberRange(0, 14)], default=0)
    note = StringField("Note (optional)", validators=[Optional(), Length(max=200)])
    submit = SubmitField("Save check-in")


class ProfileForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(2, 80)])
    submit = SubmitField("Update name")


class PasswordForm(FlaskForm):
    current = PasswordField("Current password", validators=[DataRequired()])
    new = PasswordField("New password", validators=[DataRequired(), Length(8, 128)])
    confirm = PasswordField("Confirm new password",
                            validators=[DataRequired(), EqualTo("new", "Passwords must match.")])
    submit = SubmitField("Change password")


# ---------------------------------------------------------------------------
# 4. HELPERS
# ---------------------------------------------------------------------------
def safe_next_url(target):
    """Only allow redirects to paths on this site (prevents open-redirect attacks)."""
    if not target:
        return None
    parts = urlparse(target)
    if parts.netloc or parts.scheme or not target.startswith("/") or target.startswith("//"):
        return None
    return target


def get_owned_record_or_404(record_id):
    """Fetch a saved plan only if it belongs to the logged-in user."""
    record = db.session.get(WorkoutHistory, record_id)
    if record is None or record.user_id != current_user.id:
        abort(404)
    return record


@app.context_processor
def inject_globals():
    """Variables available in every template (used by the footer)."""
    return {"now_year": datetime.utcnow().year}


# ---------------------------------------------------------------------------
# 5. ROUTES - public pages and authentication
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    """Home page with hero section."""
    return render_template("index.html")


@app.route("/about")
def about():
    """About the project page."""
    return render_template("about.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(name=form.name.data.strip(), email=form.email.data.strip().lower())
        user.set_password(form.password.data)          # hash before saving
        db.session.add(user)
        db.session.commit()
        flash("Account created! Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash(f"Welcome back, {user.name.split()[0]}!", "success")
            return redirect(safe_next_url(request.args.get("next")) or url_for("dashboard"))
        flash("Invalid email or password.", "danger")   # same message for both cases
    return render_template("login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# 6. ROUTES - dashboard, workout generation, history, PDF
# ---------------------------------------------------------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    """Overview: stats, latest plan, progress tracker."""
    records = (WorkoutHistory.query.filter_by(user_id=current_user.id)
               .order_by(WorkoutHistory.created_at.desc()).all())
    logs = (ProgressLog.query.filter_by(user_id=current_user.id)
            .order_by(ProgressLog.created_at.asc()).all())
    latest = records[0] if records else None
    latest_data = latest.data() if latest else None

    # Progress bars: workouts this week vs plan, and weight change since first log.
    planned = latest_data["inputs"].get("days_per_week", 0) if latest_data else 0
    done = logs[-1].workouts_done if logs else 0
    week_pct = min(100, int(done / planned * 100)) if planned else 0
    weight_change = round(logs[-1].weight_kg - logs[0].weight_kg, 1) if len(logs) > 1 else 0

    form = ProgressForm()
    return render_template(
        "dashboard.html", records=records, latest=latest, latest_data=latest_data,
        logs=logs, planned=planned, done=done, week_pct=week_pct,
        weight_change=weight_change, form=form,
        chart_labels=[l.created_at.strftime("%d %b") for l in logs],
        chart_values=[l.weight_kg for l in logs])


@app.route("/progress", methods=["POST"])
@login_required
def add_progress():
    """Save a weekly progress check-in."""
    form = ProgressForm()
    if form.validate_on_submit():
        db.session.add(ProgressLog(user_id=current_user.id, weight_kg=form.weight_kg.data,
                                   workouts_done=form.workouts_done.data or 0,
                                   note=(form.note.data or "").strip()))
        db.session.commit()
        flash("Progress saved. Keep going!", "success")
    else:
        flash("Please enter valid progress values.", "danger")
    return redirect(url_for("dashboard") + "#progress")


@app.route("/workout", methods=["GET", "POST"])
@login_required
def workout_form():
    """Show the input form; on submit generate, save and show the plan."""
    form = WorkoutForm()
    if request.method == "GET":
        # Pre-fill from the last plan - got tired of retyping my own details
        # every time I tested this, so users probably would too.
        last = (WorkoutHistory.query.filter_by(user_id=current_user.id)
                .order_by(WorkoutHistory.created_at.desc()).first())
        if last:
            saved = json.loads(last.inputs or "{}")
            for field in form:
                if field.name in saved and field.name not in ("submit", "csrf_token"):
                    field.data = (str(saved[field.name]) if field.name == "days_per_week"
                                  else saved[field.name])
        else:
            form.name.data = current_user.name

    if form.validate_on_submit():
        profile = {
            "name": form.name.data.strip(), "age": form.age.data,
            "gender": form.gender.data, "height_cm": form.height_cm.data,
            "weight_kg": form.weight_kg.data, "goal": form.goal.data,
            "level": form.level.data, "location": form.location.data,
            "equipment": form.equipment.data or [],
            "days_per_week": int(form.days_per_week.data),
            "diet": form.diet.data, "injury": (form.injury.data or "").strip(),
        }
        result = generate_full_plan(profile)             # <-- the rule-based engine
        record = WorkoutHistory(
            user_id=current_user.id, goal=profile["goal"], bmi=result["bmi"],
            workout_plan=json.dumps(result["plan"]),
            diet_plan=json.dumps(result["diet"]),
            health_tips=json.dumps(result["tips"]),
            inputs=json.dumps(profile))
        db.session.add(record)
        db.session.commit()
        flash("Your personalised plan is ready!", "success")
        return redirect(url_for("result", record_id=record.id))
    return render_template("workout_form.html", form=form)


@app.route("/result/<int:record_id>")
@login_required
def result(record_id):
    record = get_owned_record_or_404(record_id)
    return render_template("result.html", record=record, data=record.data())


@app.route("/history")
@login_required
def history():
    records = (WorkoutHistory.query.filter_by(user_id=current_user.id)
               .order_by(WorkoutHistory.created_at.desc()).all())
    return render_template("history.html", records=records)


@app.route("/history/<int:record_id>/delete", methods=["POST"])
@login_required
def delete_record(record_id):
    record = get_owned_record_or_404(record_id)
    db.session.delete(record)
    db.session.commit()
    flash("Plan deleted.", "info")
    return redirect(url_for("history"))


@app.route("/download/<int:record_id>")
@login_required
def download_pdf(record_id):
    """Generate the plan as a PDF and send it as a download."""
    record = get_owned_record_or_404(record_id)
    pdf = build_plan_pdf(current_user.name, record, record.data())
    return send_file(pdf, mimetype="application/pdf", as_attachment=True,
                     download_name=f"fitplanner_plan_{record.id}.pdf")


# ---------------------------------------------------------------------------
# 7. PROFILE
# ---------------------------------------------------------------------------
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    name_form = ProfileForm(prefix="n", name=current_user.name)
    pw_form = PasswordForm(prefix="p")

    if "n-submit" in request.form and name_form.validate_on_submit():
        current_user.name = name_form.name.data.strip()
        db.session.commit()
        flash("Name updated.", "success")
        return redirect(url_for("profile"))

    if "p-submit" in request.form and pw_form.validate_on_submit():
        if current_user.check_password(pw_form.current.data):
            current_user.set_password(pw_form.new.data)
            db.session.commit()
            flash("Password changed.", "success")
            return redirect(url_for("profile"))
        flash("Current password is incorrect.", "danger")

    plans = WorkoutHistory.query.filter_by(user_id=current_user.id).count()
    return render_template("profile.html", name_form=name_form, pw_form=pw_form, plans=plans)


# ---------------------------------------------------------------------------
# 8. ERROR PAGES
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def not_found(error):
    return render_template("error.html", code=404, message="Page not found."), 404


@app.errorhandler(500)
def server_error(error):
    db.session.rollback()
    return render_template("error.html", code=500, message="Something went wrong on our side."), 500


# Create tables on start-up (does nothing if they already exist).
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    # debug=True is for development only. Never enable it on a public server.
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", host="127.0.0.1", port=5000)
