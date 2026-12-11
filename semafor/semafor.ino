#include <Keyboard.h>

// Definice pinů
const int rowPin = A0;    // společný řádek
const int colPins[3] = {2, 3, 4}; // tři sloupce (Z, I, D)

// Klávesy, které se mají odeslat
const char keys[3] = {'p', 'i', 'd'};

// Stav tlačítek (pro detekci změny)
bool lastState[3] = {false, false, false};

void setup() {
  Keyboard.begin();       // Spustí HID klávesnici
  Serial.begin(9600);     // <--- NOVÉ: Spustí komunikaci s konzolí
  
  pinMode(rowPin, OUTPUT);
  digitalWrite(rowPin, LOW);
  for (int i = 0; i < 3; i++) {
    pinMode(colPins[i], INPUT_PULLUP);
  }
}
void loop() {
  for (int i = 0; i < 3; i++) {
    bool pressed = (digitalRead(colPins[i]) == LOW); // aktivní při stisku

    if (pressed && !lastState[i]) {
      // nově stisknuto
      Keyboard.write(keys[i]);
      delay(100); // krátká prodleva proti chvění
    }

    lastState[i] = pressed;
  }

  delay(50); // stabilizace smyčky
}
