#include <PicoGamepad.h>

PicoGamepad gamepad;

// 9 tlačidiel – prevodovka
const int gearPins[9] = {2,3,4,5,6,7,8,9,10}; // 0=N, 1-7=gears, 8=R

// 2 analógové osi
const int analogXPin = 26; // napr. volant
const int analogYPin = 27; // napr. plyn/brzda

// LED pre vizuálnu kontrolu
const int ledPin = LED_BUILTIN;

// premenná pre čítanie analógu
int val;

void setup() {
  Serial.begin(115200);

  pinMode(ledPin, OUTPUT);

  // Nastavenie pinov pre tlačidlá
  for (int i = 0; i < 9; i++) {
    pinMode(gearPins[i], INPUT_PULLUP);
  }

  // Nastavenie analógových pinov
  pinMode(analogXPin, INPUT);
  pinMode(analogYPin, INPUT);
}

void loop() {
  // --- Čítanie analógových hodnôt ---
  val = analogRead(analogXPin);
  val = map(val, 0, 1023, -32767, 32767);
  gamepad.SetX(val);

  val = analogRead(analogYPin);
  val = map(val, 0, 1023, -32767, 32767);
  gamepad.SetY(val);

  // --- Čítanie prevodovky ---
  for (int i = 0; i < 9; i++) {
    gamepad.SetButton(i, false);
  }

  for (int i = 0; i < 9; i++) {
    if (digitalRead(gearPins[i]) == LOW) { // stlačené LOW
      gamepad.SetButton(i, true);
      break; // iba jeden aktívny
    }
  }

  // --- Odoslanie HID reportu ---
  gamepad.send_update();

  delay(50); // malé oneskorenie
}