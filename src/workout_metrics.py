from datetime import datetime


def calculate_workout_metrics(start_time, end_time, total_squats):

    duration_seconds = int(end_time - start_time)

    average_reps_per_minute = 0

    if duration_seconds > 0:
        average_reps_per_minute = (
            total_squats / (duration_seconds / 60)
        )

    return {
        "started_at": datetime.fromtimestamp(start_time).isoformat(),
        "ended_at": datetime.fromtimestamp(end_time).isoformat(),
        "total_squats": total_squats,
        "duration_seconds": duration_seconds,
        "average_reps_per_minute": round(
            average_reps_per_minute, 2
        )
    }