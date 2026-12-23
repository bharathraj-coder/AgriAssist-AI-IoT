import cv2
from ultralytics import YOLO

# Load pretrained YOLOv8 model
model = YOLO("yolov8n.pt")

# Supported animal classes
animals = {
    "bird", "cat", "dog", "horse",
    "sheep", "cow", "elephant",
    "bear", "zebra", "giraffe"
}

# Initialize webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Unable to open webcam")

try:
    while True:
        ret, frame = cap.read()

        if not ret:
            break

        results = model(frame, conf=0.5, verbose=False)

        for result in results:
            for box in result.boxes:

                class_id = int(box.cls.item())
                label = model.names[class_id]
                confidence = float(box.conf.item())

                if label in animals:
                    x1, y1, x2, y2 = map(
                        int, box.xyxy[0].tolist()
                    )

                    cv2.rectangle(
                        frame, (x1, y1), (x2, y2),
                        (0, 0, 255), 2
                    )

                    cv2.putText(
                        frame,
                        f"{label} {confidence:.2f}",
                        (x1, max(20, y1 - 10)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6, (0, 0, 255), 2
                    )

                    print(f"ALERT: {label} detected!")

        cv2.imshow("AgriAssist Animal Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
