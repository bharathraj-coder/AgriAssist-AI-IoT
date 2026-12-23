import argparse
import cv2
from ultralytics import YOLO

parser = argparse.ArgumentParser()
parser.add_argument("--integrated", action="store_true")
args = parser.parse_args()

model = YOLO("yolov8n.pt")

animals = {
    "bird", "cat", "dog", "horse",
    "sheep", "cow", "elephant",
    "bear", "zebra", "giraffe"
}

bridge = None
cap = cv2.VideoCapture(0)

try:
    if not cap.isOpened():
        raise RuntimeError("Webcam not available")

    if args.integrated:
        from firebase_bridge import FirebaseBridge
        bridge = FirebaseBridge()

    while True:

        if bridge:
            bridge.update_sensors()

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
                        f"{label}: {confidence:.2f}",
                        (x1, max(20, y1 - 10)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6, (0, 0, 255), 2
                    )

                    if bridge:
                        bridge.send_animal_alert(label)

        cv2.imshow("AgriAssist AI Monitoring", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()

    if bridge:
        bridge.close()
