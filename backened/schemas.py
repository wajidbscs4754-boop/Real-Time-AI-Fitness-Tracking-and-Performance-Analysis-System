from pydantic import BaseModel


class WorkoutCreate(BaseModel):
    started_at: str
    ended_at: str
    total_squats: int
    duration_seconds: int
    average_reps_per_minute: float