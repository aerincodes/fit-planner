# Viva Questions and Answers (45)

## A. Project and concept

**1. What is your project about?**
A Flask web application that takes a person's age, height, weight, gender, goal, level, location, equipment, days per week, diet and injuries, and generates a personalised weekly workout plan, diet recommendation, BMI and health tips. Plans are saved, exportable as PDF and trackable.

**2. What problem does it solve?**
People do not know what to train or eat; trainers are expensive and generic plans ignore equipment, level and injuries. FitPlanner gives an instant, personalised, free plan.

**3. Who are the users?**
Visitors (public pages) and registered users (generate and manage plans). There is no admin role in version 1.

**4. Is it AI or machine learning?**
No. It is a rule-based expert system - IF/ELSE rules and lookup tables. Benefits: explainable, testable, needs no training data, safe. AI is planned as future scope.

**5. Why did you choose Flask?**
It is lightweight, beginner-friendly, flexible and has mature extensions. Django is heavier and includes much we do not need.

**6. Why SQLite?**
It needs no server, is a single file, ideal for development and small deployments. For production at scale, we change `DATABASE_URL` to PostgreSQL; the ORM code stays the same.

**7. What is the architecture?**
Three-tier MVC-style: templates (view), Flask routes and forms (controller), SQLAlchemy models plus the workout engine (model/business logic).

## B. Flask and web basics

**8. What is a route?**
A URL mapped to a Python function with `@app.route`. Example: `/dashboard` -> `dashboard()`.

**9. What are GET and POST?**
GET requests data (opening a page); POST sends data to change something (submitting a form). We use POST for register, login, logout, delete and generating plans.

**10. What is Jinja2?**
Flask's template engine. It inserts Python variables into HTML (`{{ }}`), supports loops and conditions (`{% %}`), template inheritance (`extends`/`block`) and macros.

**11. What is template inheritance?**
`base.html` holds the common layout; child pages extend it and fill blocks, so the navbar and footer are written once.

**12. What is `url_for` and why use it?**
It builds URLs from function names, so links do not break if a route path changes; it also handles static files.

**13. What is the Post/Redirect/Get pattern?**
After a successful POST we redirect to a GET page. This prevents duplicate submissions when the user refreshes.

**14. What is `flash`?**
Stores a one-time message in the session that is shown on the next page, e.g. "Account created".

**15. What are error handlers?**
Functions registered with `@app.errorhandler(404)` that return custom error pages.

## C. Database

**16. What is an ORM?**
Object-Relational Mapper - maps Python classes to tables so we write Python instead of SQL. We use SQLAlchemy through Flask-SQLAlchemy.

**17. Describe your tables.**
`users` (id, name, email, password_hash, created_at); `workout_history` (id, user_id, goal, bmi, workout_plan, diet_plan, created_at plus health_tips and inputs); `progress_log` for weekly check-ins.

**18. What is a foreign key?**
A column referencing another table's primary key. `workout_history.user_id` references `users.id` - one user has many plans.

**19. Why store the plan as JSON text?**
The plan is a nested structure (days -> exercises). JSON keeps it intact, avoids many extra tables, and reproduces the exact plan later. Trade-off: cannot easily query inside a plan; PostgreSQL JSONB or extra tables could fix that.

**20. What does `db.create_all()` do?**
Creates any missing tables from the models. It does not modify existing tables; for schema changes use migrations (Alembic/Flask-Migrate).

**21. What is cascade delete?**
`cascade="all, delete-orphan"` deletes a user's plans and logs when the user is deleted.

## D. Security

**22. How are passwords stored?**
Only as salted hashes via `generate_password_hash` (Werkzeug). Hashing is one-way; login compares with `check_password_hash`.

**23. Why hash instead of encrypt?**
Encryption can be reversed with the key; hashing cannot. Even the developer cannot read passwords.

**24. What is CSRF and how do you prevent it?**
Cross-Site Request Forgery makes a logged-in user's browser send an unwanted request. Flask-WTF `CSRFProtect` adds a secret token to every form and rejects POSTs without it (HTTP 400). Our tests confirm this.

**25. What is XSS and how is it prevented?**
Injecting scripts into pages. Jinja2 auto-escapes output, so `<script>` typed by a user is shown as text. We also escape text in PDFs.

**26. What is SQL injection?**
Malicious SQL in input. We never build SQL strings; the ORM uses parameterised queries.

**27. What is an open redirect and how did you handle it?**
Redirecting users to an attacker's site via `?next=`. `safe_next_url` accepts only local paths.

**28. How do you stop users seeing each other's plans?**
`get_owned_record_or_404` returns 404 unless `record.user_id == current_user.id`.

**29. Why is the same message shown for wrong email and wrong password?**
So attackers cannot learn which emails are registered (user enumeration).

**30. What is SECRET_KEY?**
A key used to sign session cookies and CSRF tokens. It must be long, random and kept secret via environment variables.

## E. Workout logic

**31. How do you calculate BMI?**
BMI = weight(kg) / height(m)^2. Categories: <18.5 underweight, 18.5-24.9 normal, 25-29.9 overweight, >=30 obese.

**32. How are calories calculated?**
Mifflin-St Jeor BMR (male: 10w + 6.25h - 5a + 5; female: ... - 161) x activity factor from training days = maintenance. Then -450 kcal for weight loss, +300 muscle gain, +150 strength, 0 general; with safety minimums.

**33. How does the plan change with the goal?**
Weight loss: full-body, HIIT, cardio. Muscle gain: Push/Pull/Legs with progressive overload. Strength: squat, bench, deadlift, overhead press with 3-6 reps. General: balanced full-body, moderate cardio, mobility.

**34. How does it change with the level?**
Beginners get fewer sets and longer rest; advanced users more sets, heavier low-rep work and shorter rests in circuits, via the `get_scheme` table.

**35. What is progressive overload?**
Gradually increasing stress (reps, weight, sets) so muscles keep adapting. The result page includes a 4-week progression guide.

**36. How are injuries handled?**
Keywords (knee, back, shoulder...) map to body areas. Each exercise lists areas it should avoid; unsafe exercises are filtered out. If a medical condition is mentioned, HIIT is replaced with steady cardio and a doctor warning is added.

**37. What if the user has no equipment?**
Equipment uses any-of logic and bodyweight exercises have an empty requirement list. Big lifts have fallback chains (e.g. barbell squat -> goblet squat -> bodyweight squat).

**38. What are the limitations of your rules?**
Keyword matching can miss unusual wording; BMI ignores muscle mass; no learning from feedback; finite exercise library; not medical advice.

## F. Frontend, PDF, deployment

**39. How is the PDF made, and how is the UI responsive?**
ReportLab Platypus builds tables and paragraphs in a `BytesIO` buffer, returned with `send_file`. Responsiveness comes from Bootstrap's grid, collapsible navbar, `table-responsive` and CSS clamp/flex/grid.

**40. How do dark mode and deployment work?**
Bootstrap 5.3 `data-bs-theme` plus CSS variables; choice saved in `localStorage`, applied before first paint to avoid flicker. For deployment we run `gunicorn app:app`, set `SECRET_KEY`, and use a persistent disk or PostgreSQL because free hosts often have ephemeral storage.

## Bonus questions

**41. How would you test the application?** Use Flask's test client for routes, assertions for validation/security, and generate many profile combinations for the engine (we did 720).

**42. How would you add AI?** Collect session feedback, train a model to adjust load/volume, keep rules as safety filters, add an LLM explainer.

**43. What is the difference between `Flask-Login`'s `login_required` and CSRF protection?** The first checks *who* you are (authentication); the second checks that the request really came from our own form.

**44. Why a context processor?** To make variables like `now_year` available in every template without passing them in each route.

**45. What would you improve first?** Add migrations, automated test suite in CI, exercise images, and PostgreSQL by default.
