
from sqlalchemy import Column, Integer, String, Float

from database import Base


class Workout(Base):

    __tablename__ = "workouts"

    id = Column(Integer, primary_key=True, index=True)

    started_at = Column(String)
    ended_at = Column(String)

    total_squats = Column(Integer)
    duration_seconds = Column(Integer)

    average_reps_per_minute = Column(Float)
