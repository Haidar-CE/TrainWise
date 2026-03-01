from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserInput(BaseModel):
    gender: str
    age: int
    weight: float
    height: float
    body_fat_percentage: float
    experience_years: float

@app.get("/")
def health_check():
    return {"status": "TrainWise backend is running"}

@app.post("/workout-plan")
def get_workout_plan(user: UserInput):
    try:
        plan = generate_workout_plan(
            user.gender,
            user.age,
            user.weight,
            user.height,
            user.body_fat_percentage,
            user.experience_years,
        )
        return plan
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

push_advanced = [
    "Incline Push-ups",
    "Weighted dips",
    "elevated bike push-ups",
    "Archer push-ups"
]

push_intermediate = [
    "Push-ups",
    "Dips",
    "Archer Push-ups",
    "Bike push-ups"
]

push_beginner = [
    "Knee push-ups",
    "elevated push-ups",
    "assisted dips"
]

pull_advanced = [
    "Archer pull-ups",
    "Weighted pull-ups",
    "Weighted chin-ups",
    "High pull-ups",
    "Back lever",
    "Tuck front lever"
]

pull_intermediate = [
    "Pull-ups",
    "Archer pull-ups",
    "Ice cream maker",
    "Tuck back lever",
    "Chin-ups",
    "High pull-ups",
    "Wide pull-ups"

]

pull_beginner = [
    "Assisted pull-ups",
    "Assisted chin-ups",
    "Australian pull-ups"
]

leg_advanced = [
    "Pistol squats",
    "weighted squats",
    "weighted lunges",
    "Literal squat"
]

leg_intermediate = [
    "Pistol squat negatives",
    "literal squat",
    "lunges",
    "jumping squat"

]

leg_beginner = [
    "squat",
    "Wall sitting",
    "Kick backs"
]

core_advanced = [
    "Dragon flag",
    "weighted leg raises",
    "crunches with weight",
    "weighted plank",
    "L-sit"
]

core_intermediate = [
    "hanging leg raises",
    "crunches",
    "plank",
    "side plank"
]

core_beginner = [
    "Knee leg raises",
    "side Plank",
    "Crunches"

]

def classify_body_fat(gender: str, body_fat: float) -> str:
    """
    Classify body fat percentage into one of four categories.

    Args:
        gender: "male" or "female" (case-insensitive)
        body_fat: body fat percentage (e.g., 15.5 for 15.5%)

    Returns:
        One of: "athletic", "lean", "average", "high"
    """
    gender = gender.lower()

    ranges = {
        "male":   [(18, "athletic"), (25, "lean"), (30, "average")],
        "female": [(25, "athletic"), (32, "lean"), (38, "average")],
    }

    if gender not in ranges:
        raise ValueError(f"gender must be 'male' or 'female', got '{gender}'")

    for threshold, category in ranges[gender]:
        if body_fat < threshold:
            return category

    return "high"

def classify_training_level(
    gender: str,
    experience_years: float,
    height: float,
    weight: float,
    body_fat_percentage: float,
) -> str:
    """
    Classify a user's training level as 'beginner', 'intermediate', or 'advanced'.

    Args:
        gender:               'male' or 'female' (used for body fat classification)
        experience_years:     years of consistent training
        height:               height in meters (must be > 0)
        weight:               weight in kg
        body_fat_percentage:  body fat as a percentage (e.g. 18.5 for 18.5%)

    Returns:
        One of: 'beginner', 'intermediate', 'advanced'

    Raises:
        ValueError: if height is zero or negative
    """

    if height <= 0:
        raise ValueError(f"height must be a positive number, got {height}")

    # --- Experience score (0–2) ---
    if experience_years < 1:
        experience_score = 0
    elif experience_years < 3:
        experience_score = 1
    else:
        experience_score = 2

    # --- Body fat score (0–2) ---
    body_fat_category = classify_body_fat(gender, body_fat_percentage)

    body_fat_score = {
        "high":   0,
        "average":  1,
        "lean":     2,
        "athletic": 2,
    }.get(body_fat_category, 0)  # Defaults to 0 for any unexpected category

    # --- LBM ratio score (0–2) ---
    lbm = weight * (1 - body_fat_percentage / 100)
    lbm_ratio = lbm / height

    if lbm_ratio < 35:
        lbm_score = 0
    elif lbm_ratio <= 45:
        lbm_score = 1
    else:
        lbm_score = 2

    # --- Final classification ---
    total_score = experience_score + body_fat_score + lbm_score

    if total_score <= 2:
        return "beginner"
    elif total_score <= 4:
        return "intermediate"
    else:
        return "advanced"


def recommend_training_days(level: str) -> int:
    """
    Recommend the number of training days per week based on training level.

    Args:
        level: one of 'beginner', 'intermediate', or 'advanced'

    Returns:
        Number of recommended training days per week (3, 4, or 5)

    Raises:
        ValueError: if level is not a recognized training level
    """
    training_days = {
        "beginner":     3,
        "intermediate": 4,
        "advanced":     5,
    }

    if level not in training_days:
        raise ValueError(f"level must be 'beginner', 'intermediate', or 'advanced', got '{level}'")

    return training_days[level]


def generate_split(level: str, days_per_week: int) -> list[str]:
    """
    Generate a weekly workout split based on training level and days per week.

    Args:
        level:         one of 'beginner', 'intermediate', or 'advanced'
        days_per_week: number of training days per week

    Returns:
        List of workout day types (e.g. ['Push', 'Pull', 'Legs', ...])

    Raises:
        ValueError: if the level/days_per_week combination is not supported
    """
    splits = {
        "beginner": {
            3: ["Push", "Pull", "Legs"],
            4: ["Push", "Pull", "Legs", "Rest"],
            5: ["Push", "Pull", "Legs", "Rest", "Upper"],
        },
        "intermediate": {
            4: ["Push", "Pull", "Legs", "Rest"],
            5: ["Push", "Pull", "Legs", "Rest", "Upper"],
            6: ["Push", "Pull", "Legs", "Rest", "Upper", "Lower"],
        },
        "advanced": {
            5: ["Push", "Pull", "Legs", "Rest", "Upper"],
            6: ["Push", "Pull", "Legs", "Rest", "Upper", "Lower"],
        },
    }

    if level not in splits:
        raise ValueError(f"level must be 'beginner', 'intermediate', or 'advanced', got '{level}'")

    if days_per_week not in splits[level]:
        valid_days = sorted(splits[level].keys())
        raise ValueError(
            f"'{level}' supports {valid_days} days per week, got {days_per_week}"
        )

    return splits[level][days_per_week]



def assign_exercises(day_type: str, level: str) -> list[str]:
    """
    Assign exercises to a workout day based on day type and training level.

    Args:
        day_type: one of 'Push', 'Pull', 'Legs', 'Upper', 'Lower', 'Rest', 'Cardio'
        level:    one of 'beginner', 'intermediate', or 'advanced'

    Returns:
        List of exercise names for the given day type and level

    Raises:
        ValueError: if day_type or level is not recognized
    """
    valid_levels = {"beginner", "intermediate", "advanced"}
    if level not in valid_levels:
        raise ValueError(f"level must be 'beginner', 'intermediate', or 'advanced', got '{level}'")

    valid_day_types = {"Push", "Pull", "Legs", "Upper", "Lower", "Rest", "Cardio"}
    if day_type not in valid_day_types:
        raise ValueError(f"day_type must be one of {sorted(valid_day_types)}, got '{day_type}'")

    # --- Exercise pool ---
    exercises = {
        "push": {
            "beginner":     push_beginner,
            "intermediate": push_intermediate,
            "advanced":     push_advanced,
        },
        "pull": {
            "beginner":     pull_beginner,
            "intermediate": pull_intermediate,
            "advanced":     pull_advanced,
        },
        "legs": {
            "beginner":     leg_beginner,
            "intermediate": leg_intermediate,
            "advanced":     leg_advanced,
        },
        "core": {
            "beginner":     core_beginner,
            "intermediate": core_intermediate,
            "advanced":     core_advanced,
        },
    }

    # --- Day type mapping ---
    if day_type == "Rest":
        return []

    if day_type == "Cardio":
        return ["Jump rope", "Running", "Bike"]

    if day_type == "Push":
        return exercises["push"][level]

    if day_type == "Pull":
        return exercises["pull"][level]

    if day_type == "Legs":
        return exercises["legs"][level]

    if day_type == "Upper":
        return exercises["push"][level] + exercises["pull"][level]

    if day_type == "Lower":
        return exercises["legs"][level] + exercises["core"][level]
    return []




def validate_user_input(
    gender: str,
    age: int,
    weight: float,
    height: float,
    body_fat_percentage: float,
    experience_years: float,
) -> None:
    """
    Validate user input before processing.

    Raises:
        ValueError: if any input is outside realistic bounds
    """

    if gender.lower() not in {"male", "female"}:
        raise ValueError(f"gender must be 'male' or 'female', got '{gender}'")

    if not (10 <= age <= 80):
        raise ValueError(f"age must be between 10 and 80, got {age}")

    if not (30 <= weight <= 300):
        raise ValueError(f"weight must be between 30kg and 300kg, got {weight}")

    if not (1.0 <= height <= 2.5):
        raise ValueError(f"height must be between 1.0m and 2.5m, got {height}")

    if not (3 <= body_fat_percentage <= 70):
        raise ValueError(f"body fat must be between 3% and 70%, got {body_fat_percentage}")

    if not (0 <= experience_years <= 50):
        raise ValueError(f"experience years must be between 0 and 50, got {experience_years}")


def generate_workout_plan(
    gender: str,
    age: int,
    weight: float,
    height: float,
    body_fat_percentage: float,
    experience_years: float,
) -> dict:

    validate_user_input(gender, age, weight, height, body_fat_percentage, experience_years)  # <-- just add this line

    level      = classify_training_level(gender, experience_years, height, weight, body_fat_percentage)
    days       = recommend_training_days(level)
    split      = generate_split(level, days)
    plan       = {day: assign_exercises(day, level) for day in split}

    return {
        "level": level,
        "days_per_week": days,
        "split": split,
        "plan": plan,
    }