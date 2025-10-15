/*
 * Face Recognition Attendance System - Arduino Integration
 * Hardware: Arduino Uno + RC522 RFID + SG90 Servo
 * 
 * WIRING (Based on your existing setup):
 * RC522 RFID Module:
 *   SDA  -> Pin 10
 *   SCK  -> Pin 13
 *   MOSI -> Pin 11
 *   MISO -> Pin 12
 *   IRQ  -> Not connected
 *   GND  -> GND
 *   RST  -> Pin 8 (Changed to avoid conflict with servo)
 *   3.3V -> 3.3V
 * 
 * SG90 Servo:
 *   Orange/Yellow (Signal) -> Pin 9 (Your existing setup)
 *   Red (VCC)             -> 5V
 *   Brown (GND)           -> GND
 * 
 * LEDs (FIXED - Moved to avoid RFID conflicts):
 *   Red LED   -> Pin 4 (Closed/Fail indicator) - CHANGED FROM PIN 11!
 *   Green LED -> Pin 5 (Open/Success indicator) - CHANGED FROM PIN 12!
 * 
 * Button (Optional - for manual testing):
 *   Button -> Pin 7 (with internal pull-up)
 */

#include <SPI.h>
#include <MFRC522.h>
#include <Servo.h>

// Pin definitions - FIXED PIN CONFLICTS!
#define RST_PIN         8    // Changed from 9 to avoid servo conflict
#define SS_PIN          10
#define SERVO_PIN       9    // Your servo pin
#define LED_RED         4    // CHANGED! Red LED (was 11, conflicts with RFID MOSI)
#define LED_GREEN       5    // CHANGED! Green LED (was 12, conflicts with RFID MISO)
#define BUTTON_PIN      7    // Your button pin (optional)

// Servo positions - MATCHED TO YOUR CODE
#define SERVO_CLOSED    90   // Gate closed position (90°) - matches your code
#define SERVO_OPEN      0    // Gate open position (0°) - matches your code

// Timing constants
#define GATE_OPEN_TIME  1500  // Keep gate open for 3 seconds
#define CARD_COOLDOWN   1000  // Prevent reading same card multiple times (FASTER!)

// Initialize components
MFRC522 rfid(SS_PIN, RST_PIN);
Servo gateServo;

// State variables
String lastCardUID = "";
unsigned long lastCardTime = 0;
bool gateOpen = false;
unsigned long gateOpenTime = 0;

void setup() {
  // Initialize Serial communication with PC
  Serial.begin(115200);
  while (!Serial); // Wait for serial port to connect
  
  Serial.println("=== Arduino Face Recognition Gate ===");
  Serial.println("Initializing...");
  
  // Initialize SPI and RFID
  SPI.begin();
  rfid.PCD_Init();
  
  // Initialize Servo
  gateServo.attach(SERVO_PIN);
  gateServo.write(SERVO_CLOSED);
  
  // Initialize LED pins - YOUR SETUP
  pinMode(LED_RED, OUTPUT);
  pinMode(LED_GREEN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);  // Button with internal pull-up
  
  // Set initial LED state - Gate closed
  // Force both off first, then set correct state
  digitalWrite(LED_RED, LOW);
  digitalWrite(LED_GREEN, LOW);
  delay(100);  // Wait for both to be off
  
  digitalWrite(LED_RED, HIGH);    // Red LED on (gate closed)
  digitalWrite(LED_GREEN, LOW);   // Green LED off (make sure!)
  
  Serial.println("Initial LED state: Red ON, Green OFF");
  
  Serial.println("System Ready!");
  Serial.println("Waiting for RFID cards...");
  Serial.println("---");
}

void loop() {
  // Check for serial commands from PC
  checkSerialCommands();
  
  // Check if gate should be closed
  checkGateTimer();
  
  // Look for new RFID cards
  if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
    // Check cooldown to prevent multiple reads
    if (millis() - lastCardTime > CARD_COOLDOWN) {
      String cardUID = getCardUID();
      
      // Only process if it's a different card or cooldown has passed
      if (cardUID != lastCardUID || (millis() - lastCardTime) > CARD_COOLDOWN) {
        lastCardUID = cardUID;
        lastCardTime = millis();
        
        // Send card UID to PC via Serial
        Serial.print("RFID:");
        Serial.println(cardUID);
        
        // Visual feedback - card detected (quick green blink)
        blinkLED(LED_GREEN, 2, 100);
      }
    }
    
    // Halt PICC and stop encryption
    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();
  }
}

/**
 * Get RFID Card UID as hex string
 */
String getCardUID() {
  String uid = "";
  for (byte i = 0; i < rfid.uid.size; i++) {
    if (rfid.uid.uidByte[i] < 0x10) {
      uid += "0";
    }
    uid += String(rfid.uid.uidByte[i], HEX);
  }
  uid.toUpperCase();
  return uid;
}

/**
 * Check for commands from PC via Serial
 * Commands:
 *   OPEN_GATE    - Open the servo gate
 *   CLOSE_GATE   - Close the servo gate
 *   SUCCESS      - Visual success feedback
 *   FAIL         - Visual failure feedback
 *   PING         - Connection test
 *   STATUS       - Get current status
 */
void checkSerialCommands() {
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    if (command == "OPEN_GATE") {
      openGate();
    } 
    else if (command == "CLOSE_GATE") {
      closeGate();
    }
    else if (command == "SUCCESS") {
      showSuccess();
    }
    else if (command == "FAIL") {
      showFail();
    }
    else if (command == "PING") {
      Serial.println("PONG");
    }
    else if (command == "STATUS") {
      sendStatus();
    }
    else {
      Serial.print("UNKNOWN_COMMAND:");
      Serial.println(command);
    }
  }
}

/**
 * Open the gate servo
 */
void openGate() {
  Serial.println("ACK:OPENING_GATE");
  Serial.println("DEBUG: Turning RED OFF...");
  
  // Visual feedback FIRST - YOUR LED SETUP (INSTANT RESPONSE!)
  // IMPORTANT: Turn OFF red BEFORE turning ON green (never both ON!)
  digitalWrite(LED_RED, LOW);      // Red LED OFF first
  Serial.println("DEBUG: Red is now OFF");
  
  delay(50);                       // Longer delay to ensure red is off
  
  Serial.println("DEBUG: Turning GREEN ON...");
  digitalWrite(LED_GREEN, HIGH);   // Green LED ON when gate opens
  Serial.println("DEBUG: Green is now ON");
  Serial.println("LED STATE: Red=OFF, Green=ON");
  
  // Then move servo
  gateServo.write(SERVO_OPEN);  // 0° - Gate open
  gateOpen = true;
  gateOpenTime = millis();
  
  Serial.println("STATUS:GATE_OPEN");
}

/**
 * Close the gate servo
 */
void closeGate() {
  Serial.println("ACK:CLOSING_GATE");
  Serial.println("DEBUG: Turning GREEN OFF...");
  
  // Visual feedback FIRST - YOUR LED SETUP (INSTANT RESPONSE!)
  // IMPORTANT: Turn OFF green BEFORE turning ON red (never both ON!)
  digitalWrite(LED_GREEN, LOW);    // Green LED OFF first
  Serial.println("DEBUG: Green is now OFF");
  
  delay(50);                       // Longer delay to ensure green is off
  
  Serial.println("DEBUG: Turning RED ON...");
  digitalWrite(LED_RED, HIGH);     // Red LED ON when gate closed
  Serial.println("DEBUG: Red is now ON");
  Serial.println("LED STATE: Red=ON, Green=OFF");
  
  // Then move servo
  gateServo.write(SERVO_CLOSED);  // 90° - Gate closed
  gateOpen = false;
  
  Serial.println("STATUS:GATE_CLOSED");
}

/**
 * Check if gate should auto-close
 */
void checkGateTimer() {
  if (gateOpen && (millis() - gateOpenTime > GATE_OPEN_TIME)) {
    closeGate();
  }
}

/**
 * Show success feedback (green LED) - Just trigger gate open!
 */
void showSuccess() {
  Serial.println("ACK:SUCCESS_FEEDBACK");
  // Just open the gate - it will handle LED properly
  openGate();
}

/**
 * Show failure feedback (red LED) - Blink and keep closed
 */
void showFail() {
  Serial.println("ACK:FAIL_FEEDBACK");
  Serial.println("DEBUG: Starting FAIL sequence - Red LED will blink 3 times");
  
  // Make sure green is OFF, red stays ON
  digitalWrite(LED_GREEN, LOW);   // Green LED OFF
  digitalWrite(LED_RED, LOW);     // Turn off for blinking
  Serial.println("DEBUG: Both LEDs OFF, starting blinks...");
  
  // Blink red LED 3 times - FASTER (150ms)
  for (int i = 0; i < 3; i++) {
    Serial.print("DEBUG: Blink ");
    Serial.print(i + 1);
    Serial.println(" - RED ON");
    digitalWrite(LED_RED, HIGH);
    delay(150);
    
    Serial.println("DEBUG: RED OFF");
    digitalWrite(LED_RED, LOW);
    delay(150);
  }
  
  // Keep red ON (gate stays closed)
  Serial.println("DEBUG: Blinks complete - RED stays ON");
  digitalWrite(LED_RED, HIGH);
  digitalWrite(LED_GREEN, LOW);
  Serial.println("LED STATE: Red=ON (steady), Green=OFF");
}

/**
 * Blink an LED
 */
void blinkLED(int pin, int times, int delayMs) {
  for (int i = 0; i < times; i++) {
    digitalWrite(pin, HIGH);
    delay(delayMs);
    digitalWrite(pin, LOW);
    delay(delayMs);
  }
}

/**
 * Send current status to PC
 */
void sendStatus() {
  Serial.print("STATUS:");
  Serial.print("GATE=");
  Serial.print(gateOpen ? "OPEN" : "CLOSED");
  Serial.print(",LAST_CARD=");
  Serial.print(lastCardUID);
  Serial.print(",UPTIME=");
  Serial.println(millis() / 1000);
}

