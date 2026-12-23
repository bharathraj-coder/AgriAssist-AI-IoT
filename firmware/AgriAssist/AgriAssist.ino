#include <Arduino.h>

#define SOIL_PIN 34
#define PH_PIN 35
#define PIR_PIN 27
#define BUZZER_PIN 26

unsigned long lastReading = 0;
unsigned long alarmStart = 0;
bool alarmActive = false;

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(50);

  pinMode(SOIL_PIN, INPUT);
  pinMode(PH_PIN, INPUT);
  pinMode(PIR_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  digitalWrite(BUZZER_PIN, LOW);

  Serial.println("AgriAssist System Started");
}

void loop() {
  // Receive animal detection alert
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    if (command == "ANIMAL") {
      digitalWrite(BUZZER_PIN, HIGH);
      alarmStart = millis();
      alarmActive = true;
    }
  }

  // Stop buzzer after 3 seconds
  if (alarmActive && millis() - alarmStart >= 3000) {
    digitalWrite(BUZZER_PIN, LOW);
    alarmActive = false;
  }

  // Read sensors every 2 seconds
  if (millis() - lastReading >= 2000) {
    lastReading = millis();

    int soilRaw = analogRead(SOIL_PIN);
    int phRaw = analogRead(PH_PIN);
    int motion = digitalRead(PIR_PIN);

    Serial.print("{\"soil_raw\":");
    Serial.print(soilRaw);

    Serial.print(",\"ph_raw\":");
    Serial.print(phRaw);

    Serial.print(",\"motion\":");
    Serial.print(motion);

    Serial.println("}");
  }
}
