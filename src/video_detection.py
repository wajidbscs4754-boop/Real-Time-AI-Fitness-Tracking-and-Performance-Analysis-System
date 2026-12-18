
from pathlib import Path
from ultralytics import YOLO

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

VIDEO_PATH = BASE_DIR / "videos" / "test.mp4"
OUTPUT_DIR = BASE_DIR / "outputs"

# Check video exists
if not VIDEO_PATH.exists():
    raise FileNotFoundError(f"Video not found: {VIDEO_PATH}")

# Load pretrained YOLO model
model = YOLO("yolo11n.pt")

# Perform video object detection
results = model.predict(
    source=str(VIDEO_PATH),
    conf=0.5,
    save=True,
    show=True,
    project=str(OUTPUT_DIR),
    name="video_detection",
    exist_ok=True
)

# Display detected objects
for result in results:
    for box in result.boxes:
        class_id = int(box.cls[0])
        confidence = float(box.conf[0])
        object_name = model.names[class_id]

        print(
            f"Object: {object_name} | "
            f"Confidence: {confidence:.2f}"
        )

print("Video detection completed!")
