// Test de la carte support logger GPS (variante D v2.1) - TinyS3[D]
// Arduino IDE : carte "UM TinyS3", USB CDC On Boot = Enabled. Moniteur serie 115200.
// Verifie : bouton (IO21), piezo (IO6), bus I2C (IO8/IO9), commande GPS (IO7).
#include <Wire.h>

const int PIN_BUTTON = 21;   // SW1 vers la masse
const int PIN_PIEZO  = 6;    // J4 +
const int PIN_GPS_EN = 7;    // U3 ON (R2 100k a la masse)
const int PIN_SDA = 8, PIN_SCL = 9;

void beep(int freq, int ms) { tone(PIN_PIEZO, freq, ms); delay(ms + 20); }

void scanI2C() {
  Serial.println("Scan I2C (attendu : 0x15 BMM350, 0x36 MAX17048, 0x47 BMP581, 0x52 RV-3028, 0x69 BMI323)");
  int n = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { Serial.printf("  trouve 0x%02X\n", a); n++; }
  }
  Serial.printf("  %d peripherique(s)\n", n);
}

void setup() {
  Serial.begin(115200);
  delay(2000);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_GPS_EN, OUTPUT);
  digitalWrite(PIN_GPS_EN, LOW);          // GPS coupe
  Wire.begin(PIN_SDA, PIN_SCL);
  Serial.println("\n=== Test carte logger ===");
  beep(2000, 150);
  scanI2C();
  Serial.println("Appuie sur le bouton : bip + bascule de l'alimentation GPS (mesure GPS_V sur JP1 / trou V)");
}

bool gpsOn = false;
void loop() {
  static bool last = HIGH;
  bool b = digitalRead(PIN_BUTTON);
  if (b == LOW && last == HIGH) {
    gpsOn = !gpsOn;
    digitalWrite(PIN_GPS_EN, gpsOn ? HIGH : LOW);
    Serial.printf("Bouton appuye -> GPS %s\n", gpsOn ? "ALIMENTE" : "COUPE");
    beep(gpsOn ? 2600 : 1400, 120);
    delay(50);                             // anti-rebond
  }
  last = b;
  delay(5);
}
