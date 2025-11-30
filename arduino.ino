void setup() {
  Serial.begin(9600);
  pinMode(13, OUTPUT);
  Serial.println("Arduino ready, abuse me.");
}

void loop() {
  if (Serial.available()) {
    char cmd = Serial.read();
    if (cmd == '1') {
      digitalWrite(13, HIGH);

    } else if (cmd == '2') {
      digitalWrite(13, LOW);

    } else if (cmd == '3') {

      digitalWrite(13, HIGH);

    } else {
      Serial.println("Unknown command");
    }
  }

