&nbsp;

# PERSONALIZED WORKOUT PLAN GENERATOR USING PYTHON FLASK

&nbsp;

**A Project Report**

submitted in partial fulfilment of the requirements for the degree of

**Bachelor of Technology**
in
**Artificial Intelligence & Data Science**

&nbsp;

Submitted by

**Aryan Harpal**
Roll No.: [Roll Number]

Under the guidance of

**[Guide Name], [Designation]**

&nbsp;

**College of Technology and Engineering (CTAE), MPUAT, Udaipur**
Academic Year: [20XX - 20XX]

\newpage

# CERTIFICATE

This is to certify that the project report entitled **"Personalized Workout Plan Generator Using Python Flask"** is a bonafide work carried out by **Aryan Harpal**, Roll No. [Roll Number], in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology in Artificial Intelligence & Data Science at the College of Technology and Engineering, MPUAT, Udaipur, during the academic year [20XX - 20XX].

The work has not been submitted elsewhere for any other degree or diploma.

&nbsp;

**[Guide Name]**
Project Guide

**[HOD Name]**
Head of Department

**External Examiner**

\newpage

# DECLARATION

I hereby declare that the project report entitled **"Personalized Workout Plan Generator Using Python Flask"** submitted to the Department of Artificial Intelligence & Data Science is a record of original work done by me under the guidance of [Guide Name]. The information, code and results presented are my own except where references are given. This report has not been submitted to any other institution for any degree or diploma.

Place: Udaipur
Date: [Date]

**Aryan Harpal**

\newpage

# ACKNOWLEDGEMENT

I express my sincere gratitude to my project guide, **[Guide Name]**, for continuous guidance, encouragement and valuable suggestions during this project. I thank the Head of the Department and all faculty members of the Department of Artificial Intelligence & Data Science for providing the knowledge and facilities needed to complete this work. I also thank the open-source communities behind Python, Flask, SQLAlchemy, Bootstrap and ReportLab, whose documentation made the development smooth. Finally, I thank my family and friends for their support and motivation.

**Aryan Harpal**

\newpage

# ABSTRACT

Many people want to start exercising but do not know which exercises to do, how often, or what to eat. Personal trainers are expensive and generic online plans ignore the individual's body, goal, experience, equipment and injuries. This project, **FitPlanner**, is a responsive web application built with Python Flask, SQLite, HTML5, CSS3, Bootstrap 5 and JavaScript that generates a personalised workout plan from the user's age, gender, height, weight, goal, fitness level, workout location, equipment, available days and dietary preference.

The core of the system is a transparent **rule-based engine**. It calculates BMI and calorie needs (Mifflin-St Jeor), selects a training split by goal (full-body and HIIT for weight loss, Push/Pull/Legs for muscle gain, squat-bench-deadlift for strength, balanced training for general fitness), scales volume by level, filters exercises by available equipment, and removes exercises that stress injured body areas. The system also returns diet recommendations with macronutrient targets and health tips. Users can register securely, save plans to a history, download plans as PDF, track weight and weekly workouts on a dashboard, and switch between dark and light themes.

Security measures include salted password hashing, CSRF protection, per-user data authorisation and safe redirects. The application was tested with 38 automated functional checks and a 720-combination stress test of the generator; all passed. The project demonstrates that a simple, explainable rule-based design can deliver useful, personalised fitness guidance and can be extended later with AI coaching, wearables and mobile apps.

**Keywords:** Flask, workout planner, BMI, rule-based system, SQLite, Bootstrap, PDF export.

\newpage

# TABLE OF CONTENTS

1. Introduction
2. Problem Statement
3. Objectives
4. Literature Review
5. Methodology
6. System Design
7. Implementation
8. Testing
9. Results
10. Conclusion
11. Future Scope
12. References

*(In Word, insert an automatic Table of Contents from the Heading 1 styles to add page numbers.)*

\newpage

# 1. INTRODUCTION

## 1.1 Background
Regular physical activity reduces the risk of heart disease, diabetes, obesity and poor mental health. Yet beginners struggle with where to start, and even regular gym-goers often follow random routines that do not match their goals. A good plan depends on many personal factors: body measurements, goal, experience, available time, equipment and health limitations.

## 1.2 Overview of the project
FitPlanner is a full-stack web application. A user registers, fills a short form and receives, within a second, a 7-day workout schedule with sets, reps and rest times; a BMI report; calorie and macro targets with sample meals; and health tips. Everything is saved so the user can review, download and track progress over time.

## 1.3 Why Flask
Flask is a lightweight Python micro-framework. It is easy to learn, flexible, has a rich extension ecosystem (SQLAlchemy, Login, WTF), and scales from a student project to production using Gunicorn and a standard database.

## 1.4 Scope
The system gives *general* fitness guidance for healthy adults aged 14-80 using simple rules. It does not diagnose, treat or replace professional advice.

# 2. PROBLEM STATEMENT

Existing solutions have clear drawbacks:
- **Personal trainers** give tailored advice but are costly and not always available.
- **Generic PDF plans and videos** ignore the user's equipment, level and injuries.
- **Complex fitness apps** can be paid, heavy, or need constant internet and data sharing.
- Beginners cannot judge whether a plan is safe or suitable for them.

There is a need for a free, simple, explainable web tool that creates an individualised plan quickly, considers equipment and injuries, includes diet guidance, and lets users keep and track their plans.

# 3. OBJECTIVES

1. Build a responsive Flask web application with secure registration and login.
2. Collect complete fitness details through a validated form.
3. Calculate BMI and estimate daily calories and macronutrients.
4. Generate goal-based weekly plans for weight loss, muscle gain, strength and general fitness, adjusted for beginner, intermediate and advanced levels.
5. Adapt plans to the equipment available (home or gym) and to reported injuries.
6. Provide diet recommendations (vegetarian / non-vegetarian) and health tips.
7. Save workout history, support PDF download and provide a dashboard with progress tracking.
8. Offer a modern interface with dark/light mode that works on mobile devices.
9. Follow secure and maintainable coding practices.

# 4. LITERATURE REVIEW

**4.1 Exercise science foundations.** The American College of Sports Medicine recommends a combination of aerobic, resistance, flexibility and neuromuscular training for healthy adults (Garber et al., 2011). FitPlanner reflects this by combining strength work, cardio and mobility sessions.

**4.2 Resistance-training principles.** Progressive overload, adequate volume and rest between sets are central to muscle hypertrophy (Schoenfeld, 2010). This informs the muscle-gain split (Push/Pull/Legs) and the weekly progression guide. Lower repetition ranges with heavier loads are used for strength goals.

**4.3 Energy requirements.** The Mifflin-St Jeor equation predicts resting energy expenditure in healthy adults (Mifflin et al., 1990) and is widely used in nutrition practice. FitPlanner multiplies it by an activity factor and adjusts for the goal.

**4.4 BMI.** The World Health Organization classifies adults as underweight (<18.5), normal (18.5-24.9), overweight (25-29.9) and obese (>=30). BMI is a quick screening tool but does not distinguish muscle from fat, which is stated in the application's tips.

**4.5 Existing applications.** Commercial fitness apps and coaching platforms offer logging, video libraries and AI recommendations, but are usually subscription-based and opaque in how plans are chosen. Academic and hobby recommender systems often use machine learning, which requires data and is hard to explain. A rule-based approach is less adaptive but fully transparent, testable and suitable where no training data is available.

**4.6 Web technologies.** Flask with SQLAlchemy and Jinja2 follows the MVC pattern; Bootstrap provides a responsive grid; OWASP guidance (CSRF protection, password hashing, access control) shapes the security design.

**4.7 Research gap.** Few small, open, explainable systems combine equipment awareness, injury filtering, diet advice, PDF export and progress tracking in a single self-hosted web application. FitPlanner addresses this.

# 5. METHODOLOGY

## 5.1 Development model
An **iterative (agile-style) approach** was used: requirements -> design -> implement a small slice -> test -> refine. Slices: authentication, form, generator, persistence, PDF, dashboard, UI polish, documentation.

## 5.2 Tools and technologies
| Layer | Technology |
|---|---|
| Backend | Python 3, Flask |
| Database | SQLite via Flask-SQLAlchemy |
| Auth | Flask-Login, Werkzeug hashing |
| Forms | Flask-WTF / WTForms (CSRF + validation) |
| PDF | ReportLab |
| Frontend | HTML5, CSS3, Bootstrap 5, JavaScript, Chart.js |
| Server | Gunicorn (production) |

## 5.3 Rule-based generation method
1. **Validate** inputs.
2. **Compute** BMI = kg / m^2; classify with WHO bands.
3. **Estimate energy**: BMR (Mifflin-St Jeor) x activity factor (1.35 for 2 days to 1.72 for 6 days) -> maintenance calories. Target = maintenance -450 (weight loss), +300 (muscle gain), +150 (strength), 0 (general). Safety floors apply.
4. **Choose split** from `GOAL_SPLITS[goal][days]`.
5. **Schedule** training days across the week with rest days between.
6. **Select exercises** for each day template: category -> equipment available -> injury-safe -> sorted by priority -> rotated for variety.
7. **Apply scheme** (sets, reps, rest) from level and style.
8. **Diet**: protein 1.4-1.8 g/kg, fat 25 % of calories, carbohydrates the remainder; sample meals by diet type.
9. **Tips**: BMI category, level, age, location, goal, injuries; always a medical disclaimer.

| Goal | Split | Style |
|---|---|---|
| Weight loss | Full body A/B/C + HIIT + steady cardio | Circuits, 12-15 reps, short rest |
| Muscle gain | Push / Pull / Legs | 6-12 reps, progressive overload |
| Strength | Squat / Bench / Deadlift / Press | 3-6 reps, long rest |
| General fitness | Full body + moderate cardio + mobility | 8-12 reps, balanced |

| Level | Volume | Rest | Notes |
|---|---|---|---|
| Beginner | Fewer sets (2-3) | Longer | Technique first |
| Intermediate | 3-4 sets | Moderate | Add load weekly |
| Advanced | 4-5 sets | Shorter / heavy | Deload every 4-6 weeks |

# 6. SYSTEM DESIGN

## 6.1 Architecture
Three-tier: browser (Jinja2 HTML + Bootstrap + JS) -> Flask application (routes, forms, engine, PDF) -> SQLite database. See SRS section 8.

## 6.2 Module design
| Module | Responsibility |
|---|---|
| Authentication | Register, login, logout, hashing, session |
| Workout form | Collect and validate data |
| Workout engine | BMI, plan, diet, tips |
| History | Save, list, view, delete |
| PDF export | Build downloadable document |
| Dashboard / progress | Stats, check-ins, chart |
| Profile | Update name, password |

## 6.3 Database design
Tables `users`, `workout_history` (as specified) and `progress_log` (added for progress tracking). Full column definitions are in the SRS (section 7).

## 6.4 Data flow
User -> Validate -> Engine -> Save (database) -> Result page -> PDF. See SRS section 6.

## 6.5 UI design
Gradient background, glassmorphism cards, hero illustration, animated scroll-reveal cards, icons, progress bars, hover effects, collapsible navbar, dark/light theme, accessible forms.

# 7. IMPLEMENTATION

## 7.1 Project structure
`app.py`, `utils/workout_generator.py`, `utils/pdf_export.py`, `templates/` (11 files), `static/css`, `static/js`, `static/images`, `static/vendor`. See README.

## 7.2 Key implementation points
- **Models** are Python classes; the plan, diet, tips and inputs are stored as JSON text so a saved plan can be reproduced exactly.
- **Authentication** uses `generate_password_hash` (salted, slow hash) and Flask-Login sessions with HttpOnly, SameSite cookies.
- **Security**: CSRF tokens on every POST (including logout and delete), ownership check returning 404 for other users' records, open-redirect guard on `next`, auto-escaped Jinja output.
- **Generator**: data-driven; adding an exercise means adding one tuple. Fallback chains guarantee that every day has exercises even with no equipment or many injuries.
- **PDF** is created in memory with ReportLab and streamed with `send_file`.
- **Front-end**: local Bootstrap/Chart.js files so the app works offline; `IntersectionObserver` for animations; `localStorage` for theme.

## 7.3 Sample code (engine entry point)
```python
def generate_full_plan(profile):
    bmi = calculate_bmi(profile["weight_kg"], profile["height_cm"])
    category = bmi_category(bmi)
    injured, medical = detect_injuries(profile.get("injury", ""))
    return {
        "bmi": bmi, "bmi_category": category,
        "goal_label": GOAL_LABELS[profile["goal"]],
        "plan": build_weekly_plan(profile),
        "progression": progression_plan(profile["goal"]),
        "diet": build_diet(profile, bmi),
        "tips": build_health_tips(profile, bmi, category, injured, medical),
    }
```

# 8. TESTING

## 8.1 Strategy
Unit-style tests of the generator, functional tests of every route using Flask's test client, security tests, and manual visual checks in a headless Chrome browser at desktop and mobile widths.

## 8.2 Generator stress test
All combinations of 4 goals x 3 levels x 2 locations x 5 day-counts x 2 injury inputs x 3 equipment sets = **720 plans** were generated. Result: every plan had exactly the requested number of training days and **no empty training day**.

## 8.3 Functional and security test cases (all passed)
| # | Test | Expected | Result |
|---|---|---|---|
| 1 | Open Home, About, Login, Register | HTTP 200 | Pass |
| 2 | Open Dashboard, Workout, History, Profile, Result, Download without login | Redirect to login | Pass |
| 3 | Unknown URL | Custom 404 | Pass |
| 4 | Register valid user | Redirect to login | Pass |
| 5 | Register duplicate email | Error shown | Pass |
| 6 | Register password without a number | Error shown | Pass |
| 7 | Password stored | Hash, not plain text | Pass |
| 8 | Login wrong password | "Invalid email or password" | Pass |
| 9 | Login with `next=//evil.com` | No redirect off-site | Pass |
| 10 | Generate plan (knee pain, home, dumbbells + bands) | Redirect to result | Pass |
| 11 | Result page content | Push Day shown; lunges removed (knee filter) | Pass |
| 12 | PDF download | Valid `%PDF` file | Pass |
| 13 | Invalid age/height | Validation messages | Pass |
| 14 | Save two progress check-ins | Chart present on dashboard | Pass |
| 15 | History lists plans | Both plans visible | Pass |
| 16 | Form pre-fill from last plan | Previous values shown | Pass |
| 17 | Change name and password | Success | Pass |
| 18 | Another user opens / downloads / deletes my plan | 404 | Pass |
| 19 | Owner deletes plan | Plan removed | Pass |
| 20 | POST without CSRF token | HTTP 400 | Pass |

(Total 38 individual assertions.)

## 8.4 Manual UI testing
Pages were checked in light and dark mode and at 1366 px and 390 px widths. Navigation collapses to a menu on mobile, cards stack, tables scroll horizontally.

# 9. RESULTS

- A complete plan is generated in well under a second.
- Example: a 24-year-old, 175 cm, 78 kg male, muscle-gain goal, intermediate, 4 days/week at home with dumbbells, bands and pull-up bar and "mild lower back stiffness" received: BMI 25.5 (Overweight), 3030 kcal, 140 g protein, 428 g carbohydrate, 84 g fat; Monday Push, Tuesday Pull, Thursday Legs, Friday Arms & Shoulders; back-stressing moves removed.
- The progress tracker shows weight trend as a line chart and "workouts completed vs planned" as a progress bar.
- PDF output contains the profile summary, every day's table, progression guide, diet table and tips.
- Screenshots of all pages are in `docs/screenshots` and described in `04_GUI_SCREENSHOTS.md`.

**Limitations:** keyword-based injury detection can miss unusual wording; BMI ignores body composition; the engine does not learn from feedback; the exercise library is finite; not a substitute for professional advice.

# 10. CONCLUSION

FitPlanner meets its objectives: it provides secure accounts, a validated input form, explainable rule-based workout, diet and health recommendations, saved history, PDF export, a progress dashboard and a modern responsive interface. The modular design keeps the logic easy to test and extend. The project shows how a small, transparent system can deliver real value and forms a solid base for AI-driven and mobile extensions.

# 11. FUTURE SCOPE

AI fitness coach, mobile application, wearable integration, real-time calorie tracking and a trainer marketplace (see `05_FUTURE_SCOPE.md`). Other ideas: exercise videos, multi-language support, email reminders, admin panel, PostgreSQL by default.

# 12. REFERENCES

1. Garber, C. E., et al. (2011). Quantity and quality of exercise for developing and maintaining cardiorespiratory, musculoskeletal, and neuromotor fitness in apparently healthy adults. *Medicine & Science in Sports & Exercise*, 43(7), 1334-1359.
2. Schoenfeld, B. J. (2010). The mechanisms of muscle hypertrophy and their application to resistance training. *Journal of Strength and Conditioning Research*, 24(10), 2857-2872.
3. Mifflin, M. D., et al. (1990). A new predictive equation for resting energy expenditure in healthy individuals. *American Journal of Clinical Nutrition*, 51(2), 241-247.
4. World Health Organization. Body mass index (BMI) classification for adults.
5. Flask documentation - https://flask.palletsprojects.com
6. Flask-SQLAlchemy / SQLAlchemy documentation - https://docs.sqlalchemy.org
7. Flask-Login and Flask-WTF documentation.
8. ReportLab User Guide - https://docs.reportlab.com
9. Bootstrap 5 documentation - https://getbootstrap.com
10. Chart.js documentation - https://www.chartjs.org
11. OWASP Top 10 - https://owasp.org/www-project-top-ten/

*(Please verify each reference against the original source before submission and add any papers your guide recommends.)*
