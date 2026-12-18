
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

WORKOUT_FILE = OUTPUT_DIR / "workouts.json"


def save_workout(workout_data):

    workouts = []

    if WORKOUT_FILE.exists():
        with open(WORKOUT_FILE, "r") as file:
            workouts = json.load(file)

    workouts.append(workout_data)

    with open(WORKOUT_FILE, "w") as file:
        json.dump(workouts, file, indent=4)

    print("Workout saved successfully!")


def get_workout_history():

    if not WORKOUT_FILE.exists():
        return []

    with open(WORKOUT_FILE, "r") as file:
        workouts = json.load(file)

    return workouts
def get_workout_statistics():

    workouts = get_workout_history()

    if not workouts:
        return {
            "total_workouts": 0,
            "total_squats": 0,
            "total_duration_seconds": 0,
            "average_reps_per_minute": 0
        }

    total_workouts = len(workouts)

    total_squats = sum(
        workout["total_squats"] for workout in workouts
    )

    total_duration = sum(
        workout["duration_seconds"] for workout in workouts
    )

    average_reps = 0

    if total_duration > 0:
        average_reps = total_squats / (total_duration / 60)

    return {
        "total_workouts": total_workouts,
        "total_squats": total_squats,
        "total_duration_seconds": total_duration,
        "average_reps_per_minute": round(average_reps, 2)
    }