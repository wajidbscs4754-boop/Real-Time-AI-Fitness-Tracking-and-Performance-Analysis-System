
from pathlib import Path
from ultralytics import YOLO

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

IMAGE_PATH = BASE_DIR / "images" / "test.jpg"
VIDEO_PATH = BASE_DIR / "videos" / "test.mp4"

OUTPUT_DIR = BASE_DIR / "outputs"

# Select input: "image" or "video"
SOURCE_TYPE = "image"

if SOURCE_TYPE == "image":
    SOURCE_PATH = IMAGE_PATH
else:
    SOURCE_PATH = VIDEO_PATH

# Check input exists
if not SOURCE_PATH.exists():
    raise FileNotFoundError(f"File not found: {SOURCE_PATH}")

# Load pretrained YOLO Pose model
model = YOLO("yolo11n-pose.pt")

# Run pose detection
results = model.predict(
    source=str(SOURCE_PATH),
    conf=0.5,
    save=True,
    show=True,
    project=str(OUTPUT_DIR),
    name="pose_detection",
    exist_ok=True
)

# COCO 17 keypoint names
KEYPOINT_NAMES = [
    "nose",
    "left_eye",
    "right_eye",
    "left_ear",
    "right_ear",
    "left_shoulder",
    "right_shoulder",
    "left_elbow",
    "right_elbow",
    "left_wrist",
    "right_wrist",
    "left_hip",
    "right_hip",
    "left_knee",
    "right_knee",
    "left_ankle",
    "right_ankle"
]

# Extract keypoints
for result in results:

    if result.keypoints is None:
        continue

    coordinates = result.keypoints.xy

    for person_id, person in enumerate(coordinates):

        print(f"\nPerson {person_id + 1}")

        for index, point in enumerate(person):

            x = int(point[0])
            y = int(point[1])

            keypoint_name = KEYPOINT_NAMES[index]

            print(
                f"{keypoint_name}: "
                f"x={x}, y={y}"
            )

print("\nPose detection completed!")
