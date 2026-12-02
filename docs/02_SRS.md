# Software Requirements Specification (SRS)
**Project:** Personalized Workout Plan Generator Using Python Flask (FitPlanner)
**Version:** 1.0

## 1. Introduction

### 1.1 Purpose
This document specifies the requirements of FitPlanner, a web application that generates personalised workout plans, diet recommendations and health tips. It is intended for developers, testers, evaluators and project guides.

### 1.2 Scope
FitPlanner allows a registered user to submit fitness details and instantly receive a weekly workout plan, BMI, diet outline and health tips. Plans are saved, can be exported to PDF, and progress can be tracked. The system is rule-based (no machine learning), runs in a browser, and stores data in SQLite.
**Out of scope (v1.0):** payments, real-time coaching, wearables, medical diagnosis, social features.

### 1.3 Definitions
| Term | Meaning |
|---|---|
| BMI | Body Mass Index = kg / m^2 |
| BMR | Basal Metabolic Rate (Mifflin-St Jeor) |
| CSRF | Cross-Site Request Forgery |
| HIIT | High-Intensity Interval Training |
| PPL | Push / Pull / Legs split |
| ORM | Object-Relational Mapper (SQLAlchemy) |

### 1.4 Overview
Sections 2-3 describe the product and its requirements; 4-8 give models and architecture.

## 2. Overall Description
- **Product perspective:** a standalone client-server web application (Flask server, browser client).
- **Users:** (a) *Visitor* - sees public pages; (b) *Registered user* - generates and manages plans. There is no administrator role in v1.0.
- **Operating environment:** Python 3.10+, any modern browser (Chrome, Edge, Firefox, Safari), Windows/Linux/macOS server.
- **Constraints:** SQLite single-file database; rule-based logic; general guidance only.
- **Assumptions:** users enter honest data; users have internet access to the hosted site (assets are bundled, so CDN access is not needed).

## 3. Functional Requirements

| ID | Requirement |
|---|---|
| FR-1 | The system shall allow a visitor to register with name, email and password. |
| FR-2 | The system shall reject duplicate emails and passwords shorter than 8 characters or lacking a letter and a number. |
| FR-3 | The system shall store passwords only as salted hashes. |
| FR-4 | The system shall allow login (with optional remember-me) and logout. |
| FR-5 | The system shall restrict dashboard, plan, history, profile and download pages to logged-in users. |
| FR-6 | The system shall collect: full name, age, gender, height, weight, goal, level, location, equipment, days per week, diet, injury/medical text. |
| FR-7 | The system shall validate inputs (age 14-80, height 120-230 cm, weight 30-250 kg, days 2-6) on the server. |
| FR-8 | The system shall calculate BMI and its WHO category. |
| FR-9 | The system shall generate a 7-day plan appropriate to the goal (weight loss, muscle gain, strength, general fitness). |
| FR-10 | The system shall scale sets, reps and rest for beginner, intermediate and advanced levels. |
| FR-11 | The system shall use only equipment the user has (home) or full equipment (gym). |
| FR-12 | The system shall remove exercises that stress body areas mentioned in the injury text and replace HIIT with steady cardio when a medical condition is mentioned. |
| FR-13 | The system shall produce calorie, protein, carbohydrate, fat and water targets and vegetarian / non-vegetarian meal suggestions. |
| FR-14 | The system shall produce health tips based on BMI, goal, level, age, location and injuries. |
| FR-15 | The system shall save every generated plan to the user's history. |
| FR-16 | The system shall let the user view and delete saved plans. |
| FR-17 | The system shall export any saved plan as a PDF. |
| FR-18 | The system shall provide a dashboard with plan count, latest BMI, goal and progress. |
| FR-19 | The system shall let users log weight and weekly completed workouts and display them as a chart and progress bars. |
| FR-20 | The system shall let users change their name and password. |
| FR-21 | The system shall provide a dark/light theme toggle remembered between visits. |
| FR-22 | The system shall show clear error messages for invalid input and friendly 404/500 pages. |

## 4. Non-Functional Requirements

| Category | Requirement |
|---|---|
| Performance | Plan generation and page render under 1 s on a typical server; PDF under 2 s. |
| Security | Password hashing, CSRF tokens on all POSTs, HttpOnly/SameSite cookies, per-user data authorisation, open-redirect protection, auto-escaped templates, ORM (no SQL injection). |
| Usability | Responsive from 360 px phones to desktops; consistent navigation; inline validation messages. |
| Reliability | Database transactions; validation prevents bad data; errors never expose stack traces in production. |
| Maintainability | Modular code (app / generator / PDF), commented, numbered sections, pinned dependencies. |
| Portability | Runs on Windows, Linux and macOS; deployable to Render, PythonAnywhere, Railway. |
| Scalability | Stateless app (sessions in signed cookies); switch to PostgreSQL via `DATABASE_URL`. |
| Accessibility | Semantic HTML, labels for inputs, ARIA labels on icon buttons, reduced-motion support. |
| Legal/Safety | Visible disclaimer: not medical advice. |

## 5. Use Case Diagram Description

**Actors:** Visitor, Registered User. (System-internal actor: Workout Engine.)

| Use case | Actor | Description |
|---|---|---|
| UC1 View home / about | Visitor, User | Read information. |
| UC2 Register | Visitor | Create account. |
| UC3 Login | Visitor | Authenticate. |
| UC4 Logout | User | End session. |
| UC5 Enter fitness details | User | Fill workout form. |
| UC6 Generate plan | User | Triggers Workout Engine; includes UC7. |
| UC7 Calculate BMI | (included) | Part of generation. |
| UC8 View result | User | See workout, diet, tips, progression. |
| UC9 Download PDF | User | Extends UC8. |
| UC10 View history | User | List saved plans. |
| UC11 Delete plan | User | Extends UC10. |
| UC12 Log progress | User | Save weight and workouts. |
| UC13 View dashboard | User | See stats and chart. |
| UC14 Edit profile / change password | User | Account management. |
| UC15 Toggle theme | Visitor, User | Dark/light. |

*Diagram layout:* a rectangle labelled "FitPlanner System" contains the ovals UC1-UC15. The Visitor is drawn on the left connected to UC1, UC2, UC3, UC15. The Registered User is on the right connected to UC1, UC4-UC6, UC8, UC10, UC12-UC15. `<<include>>` arrows go from UC6 to UC7; `<<extend>>` arrows go from UC9 to UC8 and from UC11 to UC10. Registered User is a specialisation (generalisation arrow) of Visitor.

## 6. Data Flow Diagram Description

**Level 0 (context diagram)**
- External entity: **User**.
- One process: **0 FitPlanner System**.
- Data flows: User -> System: registration data, login credentials, fitness details, progress entries. System -> User: workout plan, BMI, diet, tips, PDF, dashboard, messages.
- Data store: **D1 Database (SQLite)**.

**Level 1**
| Process | Inputs | Outputs | Data stores |
|---|---|---|---|
| 1.0 Authentication | credentials | session / error | D1 users (read/write) |
| 2.0 Validate input | form data | clean profile / errors | - |
| 3.0 Generate plan (Workout Engine) | clean profile | plan, diet, tips, BMI | - |
| 4.0 Save & retrieve history | generated plan | stored record / saved plan | D2 workout_history |
| 5.0 Export PDF | saved plan | PDF file | D2 (read) |
| 6.0 Track progress | weight, workouts | chart data | D3 progress_log |

Flow: User -> 1.0 -> (session) -> 2.0 -> 3.0 -> 4.0 -> D2; 4.0 -> User (result page); 4.0 -> 5.0 -> User (PDF); User -> 6.0 <-> D3 -> User (dashboard).

## 7. Database Design

### 7.1 Tables
**users**
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, autoincrement |
| name | VARCHAR(80) | NOT NULL |
| email | VARCHAR(120) | UNIQUE, NOT NULL, indexed |
| password_hash | VARCHAR(255) | NOT NULL |
| created_at | DATETIME | default now (UTC) |

**workout_history**
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| user_id | INTEGER | FK -> users.id, NOT NULL, indexed |
| goal | VARCHAR(30) | NOT NULL |
| bmi | FLOAT | NOT NULL |
| workout_plan | TEXT | JSON, NOT NULL |
| diet_plan | TEXT | JSON, NOT NULL |
| health_tips | TEXT | JSON (additional) |
| inputs | TEXT | JSON of the form data (additional) |
| created_at | DATETIME | default now (UTC) |

**progress_log** (additional table for the progress tracker)
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| user_id | INTEGER | FK -> users.id, NOT NULL |
| weight_kg | FLOAT | NOT NULL |
| workouts_done | INTEGER | default 0 |
| note | VARCHAR(200) | |
| created_at | DATETIME | default now |

### 7.2 Relationships
`users 1 --- * workout_history` and `users 1 --- * progress_log`. Deleting a user cascades to both.

### 7.3 ER description
Entity USER (id, name, email, password_hash, created_at) "creates" entity WORKOUT_HISTORY (many) and "logs" entity PROGRESS_LOG (many).

## 8. System Architecture

**Style:** three-tier, MVC-like.
1. **Presentation tier** - Jinja2 templates, Bootstrap 5, CSS3, JavaScript, Chart.js (browser).
2. **Application tier** - Flask routes (controllers), Flask-WTF forms (validation), Flask-Login (sessions), `workout_generator` (business logic), `pdf_export` (reporting).
3. **Data tier** - SQLite via Flask-SQLAlchemy (models).

```
Browser  <--HTTP/HTTPS-->  Gunicorn/Flask  -->  workout_generator / pdf_export
                               |
                         SQLAlchemy ORM
                               |
                        SQLite (database.db)
```

**Security architecture:** CSRF middleware -> login check -> form validation -> ownership check -> business logic -> database.

## 9. External Interfaces
- **User interface:** 9 required pages + error page; responsive.
- **Software interfaces:** SQLite via SQLAlchemy; ReportLab for PDF.
- **Hardware:** none beyond a standard server and client device.

## 10. Acceptance Criteria
A new user can register, log in, generate a plan for each of the four goals, download its PDF, log progress, and delete the plan; another user can never open that plan; and invalid input is always rejected with a message.
