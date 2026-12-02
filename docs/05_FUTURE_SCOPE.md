# Future Scope

FitPlanner is deliberately modular: the engine (`workout_generator.py`) is separate from the web layer, and plans are stored as JSON. This makes the following upgrades straightforward.

## 1. AI Fitness Coach
- **Today:** fixed rules choose exercises.
- **Next:** keep the rules as a safe baseline and add a learning layer.
  - *Feedback loop:* after each session the user rates difficulty (too easy / right / too hard) and logs reps and weights. A simple model (gradient boosting or a contextual bandit) learns how to adjust sets, reps and load.
  - *Recommender:* collaborative filtering on anonymised user histories ("people like you progressed with...").
  - *LLM chat coach:* a conversational assistant that explains the plan, swaps exercises on request, and answers "why this exercise?", constrained by the rule engine's safety filters.
  - *Computer vision:* pose estimation (MediaPipe) from the phone camera to count reps and warn about poor form.
- **Safety:** AI suggestions must pass the same injury/medical filters; keep a "not medical advice" guard-rail.

## 2. Mobile Application
- Expose the engine as a **REST API** (`/api/v1/plans`) with token (JWT) authentication.
- Build a cross-platform app (Flutter or React Native) or convert the site into a **Progressive Web App** (service worker + manifest) for installable, offline-capable use.
- Features: push notifications for workout reminders, offline plan viewing, camera for progress photos, workout timer with rest countdown.

## 3. Wearable Integration
- Connect to Google Health Connect / Apple HealthKit / Fitbit / Garmin APIs (OAuth 2.0).
- Import: steps, heart rate, sleep, active calories, workouts.
- Use: auto-adjust the weekly plan (poor sleep or high resting heart rate -> lighter day), auto-fill the progress tracker, heart-rate-zone guidance for cardio days.

## 4. Real-Time Calorie Tracking
- Food database integration (e.g. Open Food Facts or a licensed nutrition API) with barcode scanning and an Indian-food database.
- Daily food log with calories and macros against the user's target; progress rings on the dashboard.
- Combine wearable calorie burn with food intake to show net balance and adapt targets weekly.
- WebSockets / Server-Sent Events for live updates during a workout.

## 5. Trainer Marketplace
- New roles: **Trainer** and **Admin** (role-based access control).
- Trainers create profiles, certifications, price lists and publish plan templates; users browse, filter and book.
- Trainers review a client's progress charts and edit the generated plan; chat or video sessions.
- Payments via a gateway (Razorpay/Stripe), reviews and ratings, commission model, admin moderation.

## 6. Other Improvements
| Area | Idea |
|---|---|
| Content | Exercise images/GIF/video, step-by-step form cues, bigger library, regional meal plans |
| Personalisation | Allergies, cuisine preferences, budget, time per session, deload automation |
| Engagement | Streaks, badges, leaderboards, email/WhatsApp reminders |
| Engineering | PostgreSQL by default, Alembic migrations, automated tests in CI, Docker image, caching, rate limiting, admin dashboard |
| Accessibility | Multi-language (Hindi, English), screen-reader audit, high-contrast theme |
| Data | Analytics on anonymised usage to improve the rules |

## Suggested roadmap
1. **v1.1** - REST API, PWA, exercise images.
2. **v1.2** - Food logging and calorie tracking.
3. **v2.0** - ML-based adaptation and wearable sync.
4. **v3.0** - Trainer marketplace and payments.
