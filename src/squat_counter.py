
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import math

BASE_DIR = Path(__file__).resolve().parent.parent
VIDEO_PATH = BASE_DIR / "videos" / "squat_counter.mp4"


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


if not VIDEO_PATH.exists():
    raise FileNotFoundError(f"Video not found: {VIDEO_PATH}")

model = YOLO("yolo11n-pose.pt")
cap = cv2.VideoCapture(str(VIDEO_PATH))

if not cap.isOpened():
    raise RuntimeError("Could not open video!")

while cap.isOpened():

    success, frame = cap.read()

    if not success:
        break

    results = model(frame, conf=0.5, verbose=False)
    annotated_frame = results[0].plot()
    keypoints = results[0].keypoints

    if keypoints is not None and len(keypoints.xy) > 0:

        person = keypoints.xy[0].cpu().numpy()
        confidence = keypoints.conf[0].cpu().numpy()

        left_hip = person[11]
        left_knee = person[13]
        left_ankle = person[15]

        right_hip = person[12]
        right_knee = person[14]
        right_ankle = person[16]

        left_visible = (
            np.all(left_hip > 0)
            and np.all(left_knee > 0)
            and np.all(left_ankle > 0)
            and confidence[11] >= 0.5
            and confidence[13] >= 0.5
            and confidence[15] >= 0.5
        )

        right_visible = (
            np.all(right_hip > 0)
            and np.all(right_knee > 0)
            and np.all(right_ankle > 0)
            and confidence[12] >= 0.5
            and confidence[14] >= 0.5
            and confidence[16] >= 0.5
        )

        angles = []

        if left_visible:
            left_angle = calculate_angle(
                left_hip, left_knee, left_ankle
            )
            angles.append(left_angle)

        if right_visible:
            right_angle = calculate_angle(
                right_hip, right_knee, right_ankle
            )
            angles.append(right_angle)

        if angles:

            angle = sum(angles) / len(angles)

            if angle > 160:
                position = "Standing"
            elif angle < 100:
                position = "Squatting"
            else:
                position = "Transition"

            cv2.putText(
                annotated_frame,
                f"Position: {position}",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            if left_visible:
                cv2.putText(
                    annotated_frame,
                    f"Left Knee: {int(left_angle)}",
                    (30, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2
                )

            if right_visible:
                cv2.putText(
                    annotated_frame,
                    f"Right Knee: {int(right_angle)}",
                    (30, 130),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 0),
                    2
                )

            cv2.putText(
                annotated_frame,
                f"Average Angle: {int(angle)}",
                (30, 170),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 165, 255),
                2
            )

    cv2.imshow("Squat Position Detection", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

print("Squat position detection completed!")
