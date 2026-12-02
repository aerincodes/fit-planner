"""
utils/workout_generator.py
==========================
Author: Aryan Harpal

Rule-based engine that turns a user's fitness profile into:
    * BMI + BMI category
    * A 7-day weekly workout plan
    * A diet recommendation (calories, macros, sample meals)
    * A list of health tips

I deliberately didn't use ML here. With no real user data to train on, a
model would just be guessing - plain IF/ELSE rules and lookup tables based on
standard training guidelines are easier to trust, test and explain.

Public functions
----------------
calculate_bmi(weight_kg, height_cm)  -> float
bmi_category(bmi)                    -> str
generate_full_plan(profile: dict)    -> dict
"""

# --------------------------------------------------------------------------
# 1. CONSTANTS
# --------------------------------------------------------------------------

# Every piece of equipment the form can offer. A gym user is assumed to have all.
ALL_EQUIPMENT = ["dumbbells", "barbell", "bands", "pullup_bar",
                 "kettlebell", "machines"]

# Weekdays used to lay out the weekly schedule.
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday",
            "Friday", "Saturday", "Sunday"]

# Which weekdays are training days for a given "days per week" value.
# Rest days are spread out so muscles can recover.
SCHEDULE_PATTERNS = {
    2: [0, 3],
    3: [0, 2, 4],
    4: [0, 1, 3, 4],
    5: [0, 1, 2, 4, 5],
    6: [0, 1, 2, 3, 4, 5],
}

# Words in the "injury / medical condition" box -> body area to protect.
INJURY_KEYWORDS = {
    "knee": "knee", "meniscus": "knee", "acl": "knee",
    "shoulder": "shoulder", "rotator": "shoulder",
    "back": "back", "spine": "back", "disc": "back", "sciatica": "back",
    "lumbar": "back", "slip": "back",
    "wrist": "wrist", "elbow": "wrist", "carpal": "wrist",
    "ankle": "ankle", "achilles": "ankle", "foot": "ankle",
    "hip": "hip",
}
# Words that suggest a condition where high-intensity work needs a doctor's OK.
MEDICAL_KEYWORDS = ["heart", "cardiac", "blood pressure", "hypertension",
                    "asthma", "diabet", "pregnan", "epilep", "thyroid"]


# --------------------------------------------------------------------------
# 2. EXERCISE DATABASE
# --------------------------------------------------------------------------
# Each exercise is a tuple:
#   (name, category, equipment_options, avoid_if_injured, priority)
#   * equipment_options : list - ANY one of these is enough. [] = bodyweight.
#   * avoid_if_injured  : list of body areas for which the move is unsafe.
#   * priority          : lower number = chosen first (compound lifts first).

EXERCISES = [
    # ----- PUSH (chest / shoulders / triceps) -----
    ("Barbell Bench Press",        "push", ["barbell"],    ["shoulder", "wrist"], 1),
    ("Dumbbell Bench/Floor Press", "push", ["dumbbells"],  ["shoulder"],          2),
    ("Overhead Barbell Press",     "push", ["barbell"],    ["shoulder", "back"],  3),
    ("Dumbbell Shoulder Press",    "push", ["dumbbells"],  ["shoulder"],          4),
    ("Machine Chest Press",        "push", ["machines"],   ["shoulder"],          4),
    ("Incline Dumbbell Press",     "push", ["dumbbells"],  ["shoulder"],          5),
    ("Push-ups",                   "push", [],             ["wrist", "shoulder"], 6),
    ("Incline Push-ups",           "push", [],             ["wrist"],             7),
    ("Band Chest Press",           "push", ["bands"],      [],                    7),
    ("Pike Push-ups",              "push", [],             ["shoulder", "wrist"], 8),
    ("Dumbbell Lateral Raises",    "push", ["dumbbells"],  ["shoulder"],          9),
    ("Band Lateral Raises",        "push", ["bands"],      [],                    9),
    ("Chest Fly (Dumbbell)",       "push", ["dumbbells"],  ["shoulder"],         10),
    ("Triceps Dips (Chair/Bench)", "push", [],             ["shoulder", "wrist"], 11),
    ("Overhead Triceps Extension", "push", ["dumbbells"],  ["shoulder"],         12),
    ("Triceps Pushdown (Cable)",   "push", ["machines"],   [],                   12),
    ("Diamond Push-ups",           "push", [],             ["wrist"],            13),

    # ----- PULL (back / biceps) -----
    ("Pull-ups",                   "pull", ["pullup_bar"], ["shoulder"],          1),
    ("Barbell Bent-over Row",      "pull", ["barbell"],    ["back"],              2),
    ("Lat Pulldown",               "pull", ["machines"],   [],                    3),
    ("Seated Cable Row",           "pull", ["machines"],   [],                    4),
    ("One-arm Dumbbell Row",       "pull", ["dumbbells"],  [],                    5),
    ("Band Row",                   "pull", ["bands"],      [],                    6),
    ("Band Pull-aparts",           "pull", ["bands"],      [],                    7),
    ("Inverted Table Row",         "pull", [],             ["shoulder"],          8),
    ("Superman Hold",              "pull", [],             ["back"],              9),
    ("Reverse Snow Angels",        "pull", [],             [],                   10),
    ("Dumbbell Biceps Curl",       "pull", ["dumbbells"],  ["wrist"],            11),
    ("Barbell Curl",               "pull", ["barbell"],    ["wrist"],            11),
    ("Band Biceps Curl",           "pull", ["bands"],      [],                   12),
    ("Hammer Curl",                "pull", ["dumbbells"],  [],                   13),
    ("Face Pulls (Cable)",         "pull", ["machines"],   [],                   14),

    # ----- LEGS (quads / hamstrings / glutes / calves) -----
    ("Barbell Back Squat",         "legs", ["barbell"],    ["knee", "back"],      1),
    ("Leg Press",                  "legs", ["machines"],   ["knee"],              2),
    ("Goblet Squat",               "legs", ["dumbbells", "kettlebell"], ["knee"], 3),
    ("Romanian Deadlift",          "legs", ["barbell", "dumbbells"],    ["back"], 4),
    ("Walking Lunges",             "legs", [],             ["knee", "ankle"],     5),
    ("Bulgarian Split Squat",      "legs", [],             ["knee", "ankle"],     6),
    ("Hip Thrust / Glute Bridge",  "legs", [],             [],                    7),
    ("Bodyweight Squat",           "legs", [],             ["knee"],              8),
    ("Step-ups",                   "legs", [],             ["knee", "ankle"],     9),
    ("Leg Curl (Machine)",         "legs", ["machines"],   [],                   10),
    ("Kettlebell Swing",           "legs", ["kettlebell"], ["back"],             11),
    ("Standing Calf Raises",       "legs", [],             ["ankle"],            12),
    ("Wall Sit",                   "legs", [],             ["knee"],             13),

    # ----- CORE -----
    ("Plank",                      "core", [],             ["wrist"],             1),
    ("Dead Bug",                   "core", [],             [],                    2),
    ("Bicycle Crunches",           "core", [],             [],                    3),
    ("Hanging Knee Raises",        "core", ["pullup_bar"], ["shoulder"],          4),
    ("Russian Twists",             "core", [],             ["back"],              5),
    ("Leg Raises",                 "core", [],             ["back"],              6),
    ("Bird Dog",                   "core", [],             [],                    7),
    ("Side Plank",                 "core", [],             ["shoulder", "wrist"], 8),

    # ----- CARDIO (steady, lower impact) -----
    ("Brisk Walk / Treadmill Incline Walk", "cardio", [],  [],                    1),
    ("Cycling (Stationary or Outdoor)",     "cardio", [],  [],                    2),
    ("Rowing Machine",             "cardio", ["machines"], ["back"],              3),
    ("Jump Rope",                  "cardio", [],           ["knee", "ankle"],     4),
    ("Shadow Boxing",              "cardio", [],           ["shoulder"],          5),
    ("Stair Climbing",             "cardio", [],           ["knee"],              6),

    # ----- HIIT (high intensity intervals) -----
    ("Burpees",                    "hiit", [],             ["knee", "wrist", "back", "shoulder"], 1),
    ("Mountain Climbers",          "hiit", [],             ["wrist", "shoulder"], 2),
    ("High Knees",                 "hiit", [],             ["knee", "ankle"],     3),
    ("Jumping Jacks",              "hiit", [],             ["ankle"],            4),
    ("Squat Jumps",                "hiit", [],             ["knee", "ankle"],     5),
    ("Skater Hops",                "hiit", [],             ["knee", "ankle"],     6),
    ("Kettlebell Swing (HIIT)",    "hiit", ["kettlebell"], ["back"],              7),
    ("Fast Feet Shuffle",          "hiit", [],             [],                    8),
    ("Shadow Boxing Combos",       "hiit", [],             ["shoulder"],          9),

    # ----- MOBILITY / STRETCH -----
    ("Cat-Cow",                    "mobility", [],         [],                    1),
    ("World's Greatest Stretch",   "mobility", [],         [],                    2),
    ("Hip Flexor Stretch",         "mobility", [],         [],                    3),
    ("Thoracic Rotation",          "mobility", [],         [],                    4),
    ("Hamstring Stretch",          "mobility", [],         [],                    5),
    ("Child's Pose",               "mobility", [],         [],                    6),
    ("Shoulder Dislocates (Band/Towel)", "mobility", [],   ["shoulder"],          7),
    ("Ankle Circles & Calf Stretch", "mobility", [],       [],                    8),
]

# The three "big lifts" - each has a fallback chain, best option first.
LIFT_CHAINS = {
    "squat":    ["Barbell Back Squat", "Leg Press", "Goblet Squat",
                 "Bodyweight Squat"],
    "bench":    ["Barbell Bench Press", "Dumbbell Bench/Floor Press",
                 "Machine Chest Press", "Push-ups"],
    "deadlift": ["Romanian Deadlift", "Hip Thrust / Glute Bridge"],
    "ohp":      ["Overhead Barbell Press", "Dumbbell Shoulder Press",
                 "Pike Push-ups"],
}


# --------------------------------------------------------------------------
# 3. DAY TEMPLATES
# --------------------------------------------------------------------------
# A day template says WHAT to train. A slot is (category, how_many) or
# ("lift", lift_name) for the big three lifts.
# style decides sets / reps / rest (see get_scheme()).

DAY_TYPES = {
    # --- Full-body days ---
    "full_a": {"title": "Full Body A", "focus": "Whole body - legs, push, pull, core",
               "slots": [("legs", 2), ("push", 1), ("pull", 1), ("core", 1)]},
    "full_b": {"title": "Full Body B", "focus": "Whole body - posterior chain emphasis",
               "slots": [("legs", 2), ("pull", 2), ("push", 1), ("core", 1)]},
    "full_c": {"title": "Full Body C", "focus": "Whole body - balanced circuit",
               "slots": [("legs", 1), ("push", 2), ("pull", 1), ("core", 2)]},
    # --- Cardio-flavoured days ---
    "hiit":   {"title": "HIIT Cardio Blast", "focus": "Fat burning - high intensity intervals",
               "slots": [("hiit", 5), ("core", 1)], "style": "hiit"},
    "cardio": {"title": "Steady Cardio + Core", "focus": "Endurance and calorie burn",
               "slots": [("cardio", 1), ("core", 2)], "style": "cardio"},
    "cardio_core": {"title": "Moderate Cardio + Core", "focus": "Heart health and core stability",
               "slots": [("cardio", 1), ("core", 3)], "style": "cardio"},
    "mobility_flow": {"title": "Mobility & Light Cardio", "focus": "Flexibility, posture, recovery",
               "slots": [("cardio", 1), ("mobility", 4)], "style": "mobility"},
    "active_recovery": {"title": "Active Recovery", "focus": "Gentle movement to speed recovery",
               "slots": [("mobility", 4), ("cardio", 1)], "style": "mobility"},
    # --- Push / Pull / Legs split (muscle gain) ---
    "push":  {"title": "Push Day", "focus": "Chest, shoulders, triceps",
              "slots": [("push", 5)]},
    "pull":  {"title": "Pull Day", "focus": "Back, rear shoulders, biceps",
              "slots": [("pull", 5)]},
    "legs":  {"title": "Leg Day", "focus": "Quads, hamstrings, glutes, calves",
              "slots": [("legs", 5), ("core", 1)]},
    "upper": {"title": "Upper Body", "focus": "Chest, back, shoulders, arms",
              "slots": [("push", 3), ("pull", 3)]},
    "lower": {"title": "Lower Body + Core", "focus": "Legs, glutes, core",
              "slots": [("legs", 4), ("core", 2)]},
    "arms_shoulders": {"title": "Arms & Shoulders", "focus": "Shoulders, biceps, triceps, core",
              "slots": [("push", 3), ("pull", 3), ("core", 1)]},
    # --- Strength days (big three lifts) ---
    "sq": {"title": "Squat Day", "focus": "Heavy squats + lower-body support",
           "slots": [("lift", "squat"), ("legs", 2), ("core", 1)], "style": "strength"},
    "bp": {"title": "Bench Press Day", "focus": "Heavy bench + upper-body support",
           "slots": [("lift", "bench"), ("push", 2), ("pull", 1)], "style": "strength"},
    "dl": {"title": "Deadlift Day", "focus": "Heavy hinge + back support",
           "slots": [("lift", "deadlift"), ("pull", 2), ("core", 1)], "style": "strength"},
    "ohp": {"title": "Overhead Press & Accessories", "focus": "Shoulders, upper back, arms",
            "slots": [("lift", "ohp"), ("pull", 2), ("push", 1)], "style": "strength"},
    "acc_upper": {"title": "Upper Accessory Day", "focus": "Hypertrophy accessories for the big lifts",
                  "slots": [("push", 2), ("pull", 2), ("core", 1)]},
    "acc_lower": {"title": "Lower Accessory Day", "focus": "Hypertrophy accessories for squat/deadlift",
                  "slots": [("legs", 3), ("core", 1)]},
    "str_a": {"title": "Strength A - Squat + Bench", "focus": "Two big lifts in one session",
              "slots": [("lift", "squat"), ("lift", "bench"), ("pull", 1), ("core", 1)],
              "style": "strength"},
    "str_b": {"title": "Strength B - Deadlift + Press", "focus": "Hinge and press in one session",
              "slots": [("lift", "deadlift"), ("lift", "ohp"), ("pull", 1), ("core", 1)],
              "style": "strength"},
    # --- Rest ---
    "rest":  {"title": "Rest Day", "focus": "Recovery - sleep, hydrate, light walk",
              "slots": []},
}

# Which day templates to use for each goal and number of training days.
GOAL_SPLITS = {
    "weight_loss": {
        2: ["full_a", "hiit"],
        3: ["full_a", "hiit", "full_b"],
        4: ["full_a", "hiit", "full_b", "cardio"],
        5: ["full_a", "hiit", "full_b", "cardio", "full_c"],
        6: ["full_a", "hiit", "full_b", "cardio", "full_c", "active_recovery"],
    },
    "muscle_gain": {
        2: ["upper", "lower"],
        3: ["push", "pull", "legs"],
        4: ["push", "pull", "legs", "arms_shoulders"],
        5: ["push", "pull", "legs", "upper", "lower"],
        6: ["push", "pull", "legs", "push", "pull", "legs"],
    },
    "strength": {
        2: ["str_a", "str_b"],
        3: ["sq", "bp", "dl"],
        4: ["sq", "bp", "dl", "ohp"],
        5: ["sq", "bp", "dl", "ohp", "acc_upper"],
        6: ["sq", "bp", "dl", "ohp", "acc_upper", "acc_lower"],
    },
    "general_fitness": {
        2: ["full_a", "full_b"],
        3: ["full_a", "cardio_core", "full_b"],
        4: ["full_a", "cardio_core", "full_b", "mobility_flow"],
        5: ["full_a", "cardio_core", "full_b", "mobility_flow", "full_c"],
        6: ["full_a", "cardio_core", "full_b", "mobility_flow", "full_c",
            "active_recovery"],
    },
}

# The default training style (rep scheme) for each goal.
GOAL_STYLE = {
    "weight_loss": "circuit",
    "muscle_gain": "hypertrophy",
    "strength": "hypertrophy",       # accessories; big lifts use "strength"
    "general_fitness": "general",
}

GOAL_LABELS = {
    "weight_loss": "Weight Loss",
    "muscle_gain": "Muscle Gain",
    "strength": "Strength Building",
    "general_fitness": "General Fitness",
}


# --------------------------------------------------------------------------
# 4. BASIC HEALTH CALCULATIONS
# --------------------------------------------------------------------------

def calculate_bmi(weight_kg, height_cm):
    """BMI = weight (kg) / height (m) squared, rounded to 1 decimal place."""
    height_m = height_cm / 100.0
    return round(weight_kg / (height_m ** 2), 1)


def bmi_category(bmi):
    """Return the WHO category name for a BMI value."""
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal weight"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def estimate_calories(profile, bmi):
    """
    Estimate daily calories with the Mifflin-St Jeor equation, then adjust
    for activity level (based on training days) and for the user's goal.
    Returns (maintenance_calories, target_calories).
    """
    w, h, a = profile["weight_kg"], profile["height_cm"], profile["age"]
    base = 10 * w + 6.25 * h - 5 * a
    if profile["gender"] == "male":
        bmr = base + 5
    elif profile["gender"] == "female":
        bmr = base - 161
    else:                       # "other": use the midpoint of the two formulas
        bmr = base - 78

    activity = {2: 1.35, 3: 1.45, 4: 1.55, 5: 1.65, 6: 1.72}[profile["days_per_week"]]
    maintenance = bmr * activity

    goal = profile["goal"]
    if goal == "weight_loss":
        # Moderate deficit; never eat in a deficit if already underweight.
        target = maintenance if bmi < 18.5 else maintenance - 450
    elif goal == "muscle_gain":
        target = maintenance + 300
    elif goal == "strength":
        target = maintenance + 150
    else:
        target = maintenance

    # Safety floor so the plan never recommends a starvation diet.
    floor = 1500 if profile["gender"] == "male" else 1200
    target = max(target, floor)
    return int(round(maintenance, -1)), int(round(target, -1))


# --------------------------------------------------------------------------
# 5. EXERCISE SELECTION HELPERS
# --------------------------------------------------------------------------

def detect_injuries(text):
    """
    Read the free-text injury box and return:
        (set_of_body_areas, has_medical_flag)
    Example: "bad knee and mild asthma" -> ({"knee"}, True)
    """
    text = (text or "").lower()
    areas = {area for word, area in INJURY_KEYWORDS.items() if word in text}
    medical = any(word in text for word in MEDICAL_KEYWORDS)
    return areas, medical


def _is_available(exercise, equipment):
    """True if the user has at least one required piece of equipment."""
    needed = exercise[2]
    return (not needed) or any(item in equipment for item in needed)


def _is_safe(exercise, injured_areas):
    """True if the exercise does not stress an injured area."""
    return not any(area in injured_areas for area in exercise[3])


def pick_exercises(category, count, equipment, injured_areas, offset=0, used=None):
    """
    Choose `count` exercises from a category.
    * Skips exercises the user cannot do (no equipment / injury).
    * Prefers low priority numbers (compound lifts first).
    * `offset` rotates the list so repeated days (e.g. Push twice) vary.
    * `used` is a set of names already picked that day (avoids repeats).
    """
    used = used if used is not None else set()
    pool = [e for e in EXERCISES
            if e[1] == category and _is_available(e, equipment)
            and _is_safe(e, injured_areas) and e[0] not in used]
    pool.sort(key=lambda e: e[4])
    if not pool:
        return []
    # Keep the first (most important) exercise fixed, rotate the rest.
    if offset and len(pool) > count:
        head, tail = pool[:1], pool[1:]
        shift = offset % len(tail)
        pool = head + tail[shift:] + tail[:shift]
    return [e[0] for e in pool[:count]]


def pick_lift(lift, equipment, injured_areas, used):
    """Pick the best available exercise from a big-lift fallback chain."""
    lookup = {e[0]: e for e in EXERCISES}
    for name in LIFT_CHAINS[lift]:
        ex = lookup[name]
        if _is_available(ex, equipment) and _is_safe(ex, injured_areas) \
                and name not in used:
            return name
    return None


# --------------------------------------------------------------------------
# 6. SETS / REPS / REST SCHEMES
# --------------------------------------------------------------------------

def get_scheme(style, level, is_main_lift=False):
    """
    Return (sets, reps, rest) for a training style and fitness level.
    Beginners get lower volume, advanced users get more volume / less rest.
    """
    table = {
        # style: {level: (sets, reps, rest)}
        "hypertrophy": {"beginner": (3, "10-12", "60-75 sec"),
                        "intermediate": (4, "8-12", "75 sec"),
                        "advanced": (4, "6-12", "60-90 sec")},
        "strength":    {"beginner": (3, "5", "2 min"),
                        "intermediate": (4, "4-6", "2-3 min"),
                        "advanced": (5, "3-5", "3 min")},
        "circuit":     {"beginner": (3, "12-15", "45 sec"),
                        "intermediate": (3, "12-15", "40 sec"),
                        "advanced": (4, "15", "30 sec")},
        "general":     {"beginner": (2, "10-12", "60 sec"),
                        "intermediate": (3, "10-12", "60 sec"),
                        "advanced": (3, "8-12", "45-60 sec")},
        "hiit":        {"beginner": (6, "20 sec work", "40 sec rest"),
                        "intermediate": (8, "30 sec work", "30 sec rest"),
                        "advanced": (10, "40 sec work", "20 sec rest")},
        "mobility":    {"beginner": (2, "30 sec hold", "10 sec"),
                        "intermediate": (2, "40 sec hold", "10 sec"),
                        "advanced": (3, "45 sec hold", "10 sec")},
    }
    return table[style][level]


def cardio_duration(level, goal):
    """Minutes of steady cardio, longer for fat-loss goals and higher levels."""
    base = {"beginner": 20, "intermediate": 30, "advanced": 40}[level]
    return base + (5 if goal == "weight_loss" else 0)


def core_scheme(level):
    """Core work uses time-under-tension rather than normal reps."""
    return {"beginner": (2, "20-30 sec", "30 sec"),
            "intermediate": (3, "30-40 sec", "30 sec"),
            "advanced": (3, "45-60 sec", "30 sec")}[level]


# --------------------------------------------------------------------------
# 7. BUILDING ONE TRAINING DAY
# --------------------------------------------------------------------------

def build_day(day_key, profile, equipment, injured_areas, medical, occurrence):
    """Create the dictionary for a single training day."""
    template = DAY_TYPES[day_key]
    level, goal = profile["level"], profile["goal"]
    day_style = template.get("style", GOAL_STYLE[goal])
    exercises, used = [], set()

    # Medical flag -> replace HIIT by gentle steady cardio.
    if medical and day_key == "hiit":
        template = DAY_TYPES["cardio"]
        day_style = "cardio"
        day_key = "cardio"

    for category, value in template["slots"]:
        # ---- Big lifts: low reps, heavy weight ----
        if category == "lift":
            name = pick_lift(value, equipment, injured_areas, used)
            if name:
                used.add(name)
                sets, reps, rest = get_scheme("strength", level)
                exercises.append({"name": name, "sets": sets, "reps": reps,
                                  "rest": rest,
                                  "note": "Main lift - heavy load, perfect form, "
                                          "add weight when all sets feel easy."})
            continue

        # ---- Other categories ----
        picked = pick_exercises(category, value, equipment, injured_areas,
                                offset=occurrence, used=used)
        for name in picked:
            used.add(name)
            if category == "cardio":
                mins = cardio_duration(level, goal)
                exercises.append({"name": name, "sets": 1,
                                  "reps": f"{mins} min", "rest": "-",
                                  "note": "Steady, conversational pace (can talk "
                                          "but not sing)."})
            elif category == "hiit" or day_style == "hiit":
                sets, reps, rest = get_scheme("hiit", level)
                exercises.append({"name": name, "sets": sets, "reps": reps,
                                  "rest": rest,
                                  "note": "Do one round of each move, repeat the "
                                          "circuit."})
            elif category == "mobility":
                sets, reps, rest = get_scheme("mobility", level)
                exercises.append({"name": name, "sets": sets, "reps": reps,
                                  "rest": rest, "note": "Move slowly, never force "
                                                         "a stretch."})
            elif category == "core":
                sets, reps, rest = core_scheme(level)
                exercises.append({"name": name, "sets": sets, "reps": reps,
                                  "rest": rest, "note": "Keep the core braced."})
            else:
                style = "hypertrophy" if day_style == "strength" else day_style
                sets, reps, rest = get_scheme(style, level)
                exercises.append({"name": name, "sets": sets, "reps": reps,
                                  "rest": rest,
                                  "note": progression_note(goal)})

    # Safety net: injuries / missing equipment can leave a day almost empty.
    # Top it up with safe core, leg or mobility moves so the session is useful.
    if template["slots"] and len(exercises) < 3:
        for category in ("core", "legs", "mobility"):
            for name in pick_exercises(category, 3, equipment, injured_areas,
                                       used=used):
                if len(exercises) >= 3:
                    break
                used.add(name)
                if category == "mobility":
                    sets, reps, rest = get_scheme("mobility", level)
                elif category == "core":
                    sets, reps, rest = core_scheme(level)
                else:
                    sets, reps, rest = get_scheme("general", level)
                exercises.append({"name": name, "sets": sets, "reps": reps,
                                  "rest": rest,
                                  "note": "Added because injury or equipment "
                                          "limits the usual exercises."})

    return {
        "title": template["title"],
        "focus": template["focus"],
        "rest_day": False,
        "warmup": warmup_for(day_key),
        "exercises": exercises,
        "cooldown": "5 min light stretching: hamstrings, quads, chest, back. "
                    "Slow deep breathing.",
    }


def progression_note(goal):
    """A one-line tip shown beside each exercise, based on the goal."""
    if goal == "muscle_gain":
        return "Progressive overload: add 1-2 reps or ~2.5 kg each week."
    if goal == "weight_loss":
        return "Keep rest short and move with control to keep heart rate up."
    if goal == "strength":
        return "Accessory work - keep 1-2 reps in reserve."
    return "Smooth, controlled reps; focus on good form."


def warmup_for(day_key):
    """Warm-up text depends on the kind of day."""
    if day_key in ("mobility_flow", "active_recovery"):
        return "3 min easy walking or marching on the spot."
    if day_key in ("hiit", "cardio", "cardio_core"):
        return "5 min dynamic warm-up: arm circles, leg swings, easy jog on the spot."
    return ("5-7 min warm-up: 3 min light cardio, arm circles, hip circles, "
            "bodyweight squats, then 1-2 light practice sets of the first exercise.")


def rest_day():
    """Return the dictionary used for a rest day."""
    t = DAY_TYPES["rest"]
    return {"title": t["title"], "focus": t["focus"], "rest_day": True,
            "warmup": "", "exercises": [], "cooldown": ""}


# --------------------------------------------------------------------------
# 8. WEEKLY PLAN
# --------------------------------------------------------------------------

def build_weekly_plan(profile):
    """Combine day templates and the weekday schedule into a 7-day plan."""
    # Equipment: gym users get everything, home users only what they ticked.
    if profile["location"] == "gym":
        equipment = list(ALL_EQUIPMENT)
    else:
        equipment = list(profile.get("equipment", []))

    injured, medical = detect_injuries(profile.get("injury", ""))
    days = profile["days_per_week"]
    sequence = GOAL_SPLITS[profile["goal"]][days]
    slots = SCHEDULE_PATTERNS[days]

    plan, seen = [], {}
    session_no = 0
    for idx, weekday in enumerate(WEEKDAYS):
        if idx in slots:
            key = sequence[session_no]
            session_no += 1
            occurrence = seen.get(key, 0)         # 0 first time, 1 second time ...
            seen[key] = occurrence + 1
            day = build_day(key, profile, equipment, injured, medical, occurrence)
        else:
            day = rest_day()
        day["weekday"] = weekday
        plan.append(day)
    return plan


def progression_plan(goal):
    """A simple 4-week progression guide shown on the result page."""
    if goal == "muscle_gain":
        return ["Week 1: Learn the movements, leave 2 reps in reserve.",
                "Week 2: Add 1-2 reps to every set (progressive overload).",
                "Week 3: Add 2.5 kg (or the next dumbbell) where you hit the top reps.",
                "Week 4: Deload - same exercises, 60% of the weight, then restart."]
    if goal == "strength":
        return ["Week 1: Find a weight you can lift for the target reps with good form.",
                "Week 2: Add 2.5 kg to upper-body lifts and 5 kg to lower-body lifts.",
                "Week 3: Add the same again; the last set should feel hard.",
                "Week 4: Deload - 60% of the weight, then test or restart."]
    if goal == "weight_loss":
        return ["Week 1: Build the habit - finish every session.",
                "Week 2: Shorten rests by 5 sec and add 1-2 reps per round.",
                "Week 3: Add one more round to every circuit.",
                "Week 4: Add 5 minutes to cardio sessions; take body measurements."]
    return ["Week 1: Learn the movements at an easy pace.",
            "Week 2: Add 1-2 reps or 1 more set to main exercises.",
            "Week 3: Increase cardio time by 5 minutes.",
            "Week 4: Easier recovery week, then repeat with slightly more load."]


# --------------------------------------------------------------------------
# 9. DIET PLAN
# --------------------------------------------------------------------------

MEALS = {
    # (goal group, diet type) -> list of (meal name, suggestion)
    "veg": {
        "Breakfast": "Vegetable poha / besan chilla with curd, or oats with milk, "
                     "nuts and a banana",
        "Mid-morning snack": "Roasted chana or sprouts chaat with a fruit",
        "Lunch": "2 rotis or 1 cup brown rice, dal, paneer or soya sabzi, "
                 "salad and curd",
        "Evening / pre-workout": "Banana with peanut butter, or a handful of "
                                 "nuts and dates",
        "Dinner": "Mixed-vegetable khichdi or tofu/paneer stir-fry with "
                  "sauteed vegetables and 1-2 rotis",
    },
    "non_veg": {
        "Breakfast": "2-3 egg omelette (or boiled eggs) with whole-wheat toast "
                     "and a fruit",
        "Mid-morning snack": "Greek yogurt / curd with nuts, or boiled eggs",
        "Lunch": "Grilled chicken or fish curry, 1 cup rice or 2 rotis, dal, "
                 "vegetables and salad",
        "Evening / pre-workout": "Banana with peanut butter, or boiled chana "
                                 "chaat",
        "Dinner": "Chicken / fish / egg curry with sauteed vegetables and "
                  "1-2 rotis or a small bowl of rice",
    },
}

GOAL_DIET_TIPS = {
    "weight_loss": [
        "Eat in a moderate calorie deficit - do not crash diet.",
        "Fill half your plate with vegetables and salad for fibre and fullness.",
        "Choose whole grains (oats, brown rice, millets) over refined flour.",
        "Limit sugary drinks, fried snacks and sweets to 1-2 times a week.",
        "Eat protein with every meal to protect muscle while losing fat.",
    ],
    "muscle_gain": [
        "Eat in a small calorie surplus (about 300 kcal above maintenance).",
        "Spread protein across 4-5 meals, around 25-40 g each.",
        "Have carbs plus protein within 1-2 hours after training.",
        "Add healthy fats: nuts, seeds, olive/mustard oil, ghee in moderation.",
        "Gain weight slowly - about 0.25-0.5 kg per week keeps fat gain low.",
    ],
    "strength": [
        "Eat slightly above maintenance to fuel heavy training.",
        "Have a carb-rich meal 2-3 hours before heavy sessions.",
        "Keep protein high for recovery between sessions.",
        "Do not skip meals on training days; strength drops when under-fuelled.",
    ],
    "general_fitness": [
        "Eat balanced meals: protein, complex carbs, healthy fats and vegetables.",
        "Aim for 5 portions of fruit and vegetables a day.",
        "Keep processed food and added sugar low.",
        "Eat mostly at regular times to keep energy steady.",
    ],
}


def build_diet(profile, bmi):
    """Return a diet dictionary: calories, macros, sample meals and tips."""
    maintenance, target = estimate_calories(profile, bmi)

    # Protein per kg of body weight depends on the goal.
    protein_per_kg = {"weight_loss": 1.8, "muscle_gain": 1.8,
                      "strength": 1.8, "general_fitness": 1.4}[profile["goal"]]
    protein_g = int(round(profile["weight_kg"] * protein_per_kg))
    fat_g = int(round(target * 0.25 / 9))                  # 25% of calories
    carbs_g = int(round((target - protein_g * 4 - fat_g * 9) / 4))
    carbs_g = max(carbs_g, 50)

    diet_type = "veg" if profile["diet"] == "vegetarian" else "non_veg"
    meals = [{"meal": m, "suggestion": s} for m, s in MEALS[diet_type].items()]

    tips = list(GOAL_DIET_TIPS[profile["goal"]])
    if profile["diet"] == "vegetarian":
        tips.append("Combine dal + rice/roti, and add paneer, tofu, soya, curd and "
                    "sprouts to reach your protein target. Consider checking "
                    "vitamin B12 with your doctor.")
    else:
        tips.append("Prefer grilled, baked or curry-based preparations over deep "
                    "frying; include fish 1-2 times a week if you eat it.")
    if bmi < 18.5 and profile["goal"] == "weight_loss":
        tips.insert(0, "Your BMI is in the underweight range, so this plan keeps "
                       "calories at maintenance instead of a deficit.")

    return {
        "maintenance_calories": maintenance,
        "target_calories": target,
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fat_g": fat_g,
        "water_litres": round(max(2.0, profile["weight_kg"] * 0.035), 1),
        "meals": meals,
        "tips": tips,
    }


# --------------------------------------------------------------------------
# 10. HEALTH TIPS
# --------------------------------------------------------------------------

def build_health_tips(profile, bmi, category, injured_areas, medical):
    """Collect tips that fit the user's BMI, goal, level, location and injuries."""
    tips = [
        "Sleep 7-9 hours every night - muscles recover and grow while you sleep.",
        "Drink water through the day; sip during workouts.",
        "Warm up before and stretch after every session to reduce injury risk.",
        "Stop an exercise if you feel sharp pain (not normal muscle burn).",
    ]
    if category == "Underweight":
        tips.append("Your BMI is below 18.5. Focus on nutritious calorie-dense food "
                    "and strength training; talk to a doctor if the weight loss was "
                    "unintentional.")
    elif category == "Overweight":
        tips.append("Your BMI is in the overweight range. A 0.25-0.5 kg weekly "
                    "loss through walking, training and portion control is "
                    "sustainable.")
    elif category == "Obese":
        tips.append("Your BMI is in the obese range. Start gently, favour "
                    "low-impact cardio such as walking or cycling, and consider a "
                    "check-up with your doctor before intense training.")
    else:
        tips.append("Your BMI is in the healthy range - keep your habits "
                    "consistent.")

    if profile["level"] == "beginner":
        tips.append("As a beginner, learn the form first; the weight can wait. "
                    "Two weeks of consistency beats one extreme week.")
    elif profile["level"] == "advanced":
        tips.append("Track your lifts and schedule a deload week every 4-6 weeks.")

    if profile["location"] == "home":
        tips.append("Training at home: a sturdy chair, a backpack with books and "
                    "water bottles can replace missing equipment.")

    if profile["goal"] == "weight_loss":
        tips.append("Aim for 8,000-10,000 steps daily - non-exercise movement "
                    "adds up.")
    if profile["age"] >= 45:
        tips.append("At 45+, give yourself an extra warm-up and an extra rest day "
                    "if you feel stiff; balance and mobility work matter.")
    if profile["age"] < 18:
        tips.append("Under 18: avoid maximal lifting; focus on technique and "
                    "play-based fitness with adult supervision.")

    if injured_areas:
        areas = ", ".join(sorted(injured_areas))
        tips.append(f"Injury note ({areas}): exercises that stress this area were "
                    "removed from your plan. Get a physiotherapist's advice before "
                    "returning to them.")
    if medical:
        tips.append("Because you mentioned a medical condition, HIIT was replaced "
                    "with steady cardio. Please get your doctor's approval before "
                    "starting this plan.")
    tips.append("This plan is general guidance and not medical advice.")
    return tips


# --------------------------------------------------------------------------
# 11. MAIN ENTRY POINT
# --------------------------------------------------------------------------

def generate_full_plan(profile):
    """
    Master function called from app.py.

    `profile` must contain: name, age, gender, height_cm, weight_kg, goal,
    level, location, equipment (list), days_per_week, diet, injury.
    Returns a dictionary with every part of the generated result.
    """
    bmi = calculate_bmi(profile["weight_kg"], profile["height_cm"])
    category = bmi_category(bmi)
    injured, medical = detect_injuries(profile.get("injury", ""))

    return {
        "bmi": bmi,
        "bmi_category": category,
        "goal_label": GOAL_LABELS[profile["goal"]],
        "plan": build_weekly_plan(profile),
        "progression": progression_plan(profile["goal"]),
        "diet": build_diet(profile, bmi),
        "tips": build_health_tips(profile, bmi, category, injured, medical),
    }
