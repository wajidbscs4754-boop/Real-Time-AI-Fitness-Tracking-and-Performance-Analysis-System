
import cv2
import numpy as np
import math
import time
import sys

from pathlib import Path

from ultralytics import YOLO
from workout_metrics import calculate_workout_metrics


# --------------------------------
# SQLite Database Connection
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = BASE_DIR / "backened"

sys.path.insert(0, str(BACKEND_DIR))

from database import SessionLocal
from models import Workout


# --------------------------------
# Calculate Angle
# --------------------------------

def calculate_angle(a, b, c):

    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = (
        math.atan2(c[1] - b[1], c[0] - b[0])
        - math.atan2(a[1] - b[1], a[0] - b[0])
    )

    angle = abs(radians * 180.0 / math.pi)

    if angle > 180:
        angle = 360 - angle

    return angle


# --------------------------------
# Save Workout to SQLite
# --------------------------------

def save_workout_to_db(workout_data):

    db = SessionLocal()

    try:

        workout = Workout(
            started_at=workout_data["started_at"],
            ended_at=workout_data["ended_at"],
            total_squats=workout_data["total_squats"],
            duration_seconds=workout_data["duration_seconds"],
            average_reps_per_minute=workout_data["average_reps_per_minute"]
        )

        db.add(workout)
        db.commit()
        db.refresh(workout)

        print("\nWorkout successfully saved to SQLite!")
        print(f"Workout ID: {workout.id}")

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


# --------------------------------
# Load YOLO Pose Model
# --------------------------------

model = YOLO("yolo11n-pose.pt")


# --------------------------------
# Squat Variables
# --------------------------------

counter = 0
squat_started = False


# --------------------------------
# Open Webcam
# --------------------------------

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Could not open webcam!")


window_name = "Live AI Squat Counter"

cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

start_time = time.time()


# --------------------------------
# Main Detection Loop
# --------------------------------

try:

    while cap.isOpened():

        success, frame = cap.read()

        if not success:
            break

        # Run pose detection
        results = model(frame, conf=0.5, verbose=False)

        annotated_frame = results[0].plot()

        keypoints = results[0].keypoints

        if keypoints is not None and len(keypoints.xy) > 0:

            person = keypoints.xy[0].cpu().numpy()
            confidence = keypoints.conf[0].cpu().numpy()

            # Left leg keypoints
            left_hip = person[11]
            left_knee = person[13]
            left_ankle = person[15]

            # Right leg keypoints
            right_hip = person[12]
            right_knee = person[14]
            right_ankle = person[16]

            # Left leg confidence check
            left_visible = (
                np.all(left_hip > 0)
                and np.all(left_knee > 0)
                and np.all(left_ankle > 0)
                and confidence[11] >= 0.5
                and confidence[13] >= 0.5
                and confidence[15] >= 0.5
            )

            # Right leg confidence check
            right_visible = (
                np.all(right_hip > 0)
                and np.all(right_knee > 0)
                and np.all(right_ankle > 0)
                and confidence[12] >= 0.5
                and confidence[14] >= 0.5
                and confidence[16] >= 0.5
            )

            angles = []

            # Calculate left knee angle
            if left_visible:

                left_angle = calculate_angle(
                    left_hip,
                    left_knee,
                    left_ankle
                )

                angles.append(left_angle)

                cv2.putText(
                    annotated_frame,
                    f"Left Knee: {int(left_angle)}",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

            # Calculate right knee angle
            if right_visible:

                right_angle = calculate_angle(
                    right_hip,
                    right_knee,
                    right_ankle
                )

                angles.append(right_angle)

                cv2.putText(
                    annotated_frame,
                    f"Right Knee: {int(right_angle)}",
                    (30, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 0),
                    2
                )

            # Calculate average angle
            if angles:

                angle = sum(angles) / len(angles)

                # Squat counting logic
                if angle < 100 and not squat_started:
                    squat_started = True

                if angle > 160 and squat_started:
                    counter += 1
                    squat_started = False

                cv2.putText(
                    annotated_frame,
                    f"Average Angle: {int(angle)}",
                    (30, 130),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 165, 255),
                    2
                )

        # Workout duration
        elapsed_time = int(time.time() - start_time)

        minutes = elapsed_time // 60
        seconds = elapsed_time % 60

        # Display squat count
        cv2.putText(
            annotated_frame,
            f"Squats: {counter}",
            (30, 180),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 255),
            2
        )

        # Display duration
        cv2.putText(
            annotated_frame,
            f"Duration: {minutes:02d}:{seconds:02d}",
            (30, 220),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        # Display webcam
        cv2.imshow(window_name, annotated_frame)

        # Q or ESC to exit
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q") or key == 27:
            break

        # Detect window close button (X)
        try:
            if cv2.getWindowProperty(
                window_name,
                cv2.WND_PROP_VISIBLE
            ) < 1:
                break

        except cv2.error:
            break


except KeyboardInterrupt:

    print("\nWorkout interrupted from terminal.")


finally:

    # Always release webcam
    cap.release()

    # Close all OpenCV windows
    cv2.destroyAllWindows()


# --------------------------------
# Finish Workout
# --------------------------------

end_time = time.time()

# Calculate workout analytics
workout_data = calculate_workout_metrics(
    start_time,
    end_time,
    counter
)


# --------------------------------
# Display Workout Summary
# --------------------------------

print("\n========== WORKOUT SUMMARY ==========")

print(f"Total Squats: {workout_data['total_squats']}")

print(
    f"Workout Duration: "
    f"{workout_data['duration_seconds'] // 60} minutes "
    f"{workout_data['duration_seconds'] % 60} seconds"
)

print(
    f"Average Squats Per Minute: "
    f"{workout_data['average_reps_per_minute']:.2f}"
)

print("=====================================")


# --------------------------------
# Save Workout to SQLite
# --------------------------------

save_workout_to_db(workout_data)
