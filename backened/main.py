
from fastapi import FastAPI
from schemas import WorkoutCreate
from src.workout_storage import save_workout
from src.workout_storage import get_workout_history
from src.workout_storage import get_workout_statistics
from database import Base, engine
import models
# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Fitness Tracking API",
    description="Backend API for AI-powered workout tracking",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "AI Fitness Tracking API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/workouts")
def create_workout(workout: WorkoutCreate):

    workout_data = workout.model_dump()

    save_workout(workout_data)

    return {
        "message": "Workout saved successfully!",
        "workout": workout_data
    }
@app.get("/workouts")
def get_workouts():

    workouts = get_workout_history()

    return {
        "total_workouts": len(workouts),
        "workouts": workouts
    }
@app.get("/workouts/statistics")
def workout_statistics():

    statistics = get_workout_statistics()

    return statistics