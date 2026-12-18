
from ultralytics import YOLO
import cv2

# Load pretrained YOLO model
model = YOLO("yolo11n.pt")

# Access webcam
cap = cv2.VideoCapture(0)

# Check webcam connection
if not cap.isOpened():
    raise RuntimeError("Could not open webcam!")

print("Webcam started! Press Q to exit.")

while True:

    # Read webcam frame
    success, frame = cap.read()

    if not success:
        print("Failed to read webcam frame!")
        break

    # Perform object detection
    results = model(
        frame,
        conf=0.5,
        verbose=False
    )

    # Draw bounding boxes
    annotated_frame = results[0].plot()

    # Display webcam output
    cv2.imshow("YOLO Webcam Detection", annotated_frame)

    # Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Release webcam
cap.release()

# Close windows
cv2.destroyAllWindows()

print("Webcam detection stopped!")
