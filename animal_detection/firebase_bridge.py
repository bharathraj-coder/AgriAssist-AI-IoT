import os
import json
import time
import serial
import firebase_admin
from firebase_admin import db


class FirebaseBridge:

    def __init__(self):

        firebase_admin.initialize_app(
            options={
                "databaseURL": os.environ["FIREBASE_DATABASE_URL"]
            }
        )

        self.esp32 = serial.Serial(
            os.environ.get("ESP32_PORT", "COM3"),
            115200,
            timeout=0.1
        )

        self.reference = db.reference("agriassist")
        self.last_alert = 0

        time.sleep(2)

    def update_sensors(self):

        if self.esp32.in_waiting:

            line = self.esp32.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                return

            if not isinstance(data, dict):
                return

            data["timestamp"] = int(time.time())

            self.reference.child("sensors").update(data)

            print("Sensor data uploaded:", data)

    def send_animal_alert(self, animal):

        current_time = time.monotonic()

        if self.last_alert and current_time - self.last_alert < 5:
            return

        self.last_alert = current_time

        self.esp32.write(b"ANIMAL\n")

        self.reference.child("alerts").push({
            "animal": animal,
            "message": f"{animal} detected in the field",
            "timestamp": int(time.time())
        })

        print("Animal alert sent:", animal)

    def close(self):
        self.esp32.close()
