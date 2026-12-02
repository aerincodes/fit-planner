# GUI Screenshots Section

All screenshots were captured from the running application (Chrome, 1366 px wide unless noted) and are stored in `docs/screenshots/`.
Sample user: *Aarav Sharma* (24 y, 175 cm, 78 kg).

---

## 1. Home Page - `01_home.png`
![Home](screenshots/01_home.png)

**What is visible:** Sticky glass navbar (logo, Home, About, theme toggle, Login, Sign up); a gradient hero with the headline "Your body. Your goal. Your personal plan.", two call-to-action buttons and an illustration of a dumbbell, kettlebell, stopwatch and heartbeat; a statistics strip with animated counters; six feature cards; four goal cards; a three-step "How it works"; a gradient call-to-action banner; footer.
**Purpose:** Introduces the product, builds interest and sends visitors to registration.

## 2. Register Page - `02_register.png`
![Register](screenshots/02_register.png)

**What is visible:** Glass card split in two: left a purple-teal panel with a barbell illustration; right a form with Full name, Email, Password and Confirm password fields (each with an icon) and a "Create account" button.
**Purpose:** Creates an account. Errors (duplicate email, weak password, mismatch) appear under the fields.

## 3. Login Page - `03_login.png`
![Login](screenshots/03_login.png)

**What is visible:** Similar split layout with "Welcome back"; Email and Password fields, a Remember-me checkbox, "Log in" button and a link to register.
**Purpose:** Authenticates the user and starts a session.

## 4. Dashboard - `04_dashboard.png` (dark mode: `10_dashboard_dark.png`)
![Dashboard](screenshots/04_dashboard.png)

**What is visible:** Greeting; four stat cards (plans generated, latest BMI, current goal, check-ins); a weekly strip (training days highlighted, rest days dimmed); "This week" progress bars (workouts done vs planned, weight change); a "Log progress" form; a weight-trend line chart with a check-in table.
**Purpose:** One-glance overview and the progress-tracking section.

![Dashboard dark](screenshots/10_dashboard_dark.png)

## 5. Workout Form - `05_workout_form.png`
![Workout form](screenshots/05_workout_form.png)

**What is visible:** Four numbered glass sections: (1) About you - name, age, gender, height, weight and a live BMI preview; (2) Goal & experience - goal, level, days per week; (3) Where do you train - location, diet and equipment checkboxes (hidden when "Gym" is chosen); (4) Health notes - injury/medical text area; "Generate my plan" button.
**Purpose:** Collects every input the engine needs, with inline validation.

## 6. Result Page - `06_result.png` (diet tab: `06b_result_diet.png`)
![Result](screenshots/06_result.png)

**What is visible:** Plan title with goal badge and buttons (Download PDF, Print, New plan); BMI card with colour-coded gauge and category badge; Daily targets card (calories, protein, carbs, fat with macro bars); tabs - Workout (accordion for Monday-Sunday with warm-up, exercise table, cool-down), Diet, Health tips, 4-week progression; injury note.
**Purpose:** Presents the complete generated plan and lets the user export it.

![Diet tab](screenshots/06b_result_diet.png)

## 7. History Page - `07_history.png`
![History](screenshots/07_history.png)

**What is visible:** Cards for every saved plan with goal badge, date, level, days per week, location, diet, BMI, weight, calories and the buttons View, PDF and Delete (with confirmation).
**Purpose:** Lets users revisit, download or remove earlier plans.

## 8. Profile Page - `08_profile.png`
![Profile](screenshots/08_profile.png)

**What is visible:** Gradient avatar with the user's initial, name, email, plan count, member-since badge; "Edit profile" and "Change password" cards.
**Purpose:** Account management.

## 9. About Project Page - `09_about.png`
![About](screenshots/09_about.png)

**What is visible:** Project objective, a numbered "How the plan is created" list, technology badges, three highlight cards (secure, responsive, dark/light) and a medical disclaimer.
**Purpose:** Explains the project, technology and safety notice.

## 10. Mobile view - `11_home_mobile.png` (390 px)
![Mobile](screenshots/11_home_mobile.png)

**What is visible:** Hero stacks vertically; navbar collapses into a hamburger menu.
**Purpose:** Demonstrates responsive design.

---

*Tip for your printed report:* retake the screenshots on your own machine after running the app (`python app.py`) so your own name appears, and keep the same filenames.
