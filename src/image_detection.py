
from pathlib import Path
from ultralytics import YOLO
import cv2

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

IMAGE_PATH = BASE_DIR / "images" / "test.jpg"
OUTPUT_DIR = BASE_DIR / "outputs"

# Check image exists
if not IMAGE_PATH.exists():
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

# Load pretrained YOLO model
model = YOLO("yolo11n.pt")

# Perform object detection
results = model.predict(
    source=str(IMAGE_PATH),
    conf=0.5,
    save=True,
    show=False,
    project=str(OUTPUT_DIR),
    name="image_detection",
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

    # Display annotated image
    annotated_image = result.plot()

    cv2.imshow("YOLO Object Detection", annotated_image)

    # Wait until any key is pressed
    cv2.waitKey(0)

    # Close window
    cv2.destroyAllWindows()

print("Image detection completed!")
