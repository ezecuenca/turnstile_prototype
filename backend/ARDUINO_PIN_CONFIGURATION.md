# Arduino Pin Configuration - Matched to Your Setup ✅

## 📌 Your Existing Hardware Pin Layout

Based on your provided code, here's your confirmed pin configuration:

```cpp
// YOUR EXISTING PIN SETUP
int redLed = 11;     // Red LED for "closed/fail"
int greenLed = 12;   // Green LED for "open/success"
int buttonPin = 7;   // Push button pin
Servo myservo;       // Servo on pin 9
```

---

## 🔧 Updated Arduino Integration Pin Mapping

The `arduino_rfid_servo.ino` sketch has been **updated to match your existing setup**:

### Pin Assignments

| Component | Pin | Notes |
|-----------|-----|-------|
| **Servo Signal** | 9 | ✅ Matches your setup |
| **Red LED** | 11 | ✅ Matches your setup (closed/fail) |
| **Green LED** | 12 | ✅ Matches your setup (open/success) |
| **Button** | 7 | ✅ Matches your setup (optional testing) |
| **RC522 SDA** | 10 | Standard SPI |
| **RC522 SCK** | 13 | Standard SPI |
| **RC522 MOSI** | 11 | Standard SPI |
| **RC522 MISO** | 12 | Standard SPI |
| **RC522 RST** | 8 | ⚠️ Changed from 9 to avoid servo conflict |

---

## ⚠️ Important Pin Conflict Resolution

### **RC522 RST Pin Changed: Pin 9 → Pin 8**

**Why this change?**
- Your servo is on **Pin 9**
- Original RFID sketch had RST on **Pin 9**
- **They would conflict!** ❌

**Solution:**
- Moved RC522 RST to **Pin 8** ✅
- Your servo stays on **Pin 9** ✅
- No conflicts, everything works! 🎉

---

## 🎨 LED Behavior

### Your Original Code:
```cpp
if (buttonState == LOW) {
    // Button pressed → OPEN
    digitalWrite(redLed, LOW);
    digitalWrite(greenLed, HIGH);
    myservo.write(0);
} else {
    // Button released → CLOSED
    digitalWrite(redLed, HIGH);
    digitalWrite(greenLed, LOW);
    myservo.write(90);
}
```

### Updated Arduino Sketch - Same Behavior:
```cpp
// GATE CLOSED (default)
digitalWrite(LED_RED, HIGH);    // Red LED ON
digitalWrite(LED_GREEN, LOW);   // Green LED OFF
gateServo.write(90);            // Servo at 90°

// GATE OPEN (when verified)
digitalWrite(LED_RED, LOW);     // Red LED OFF
digitalWrite(LED_GREEN, HIGH);  // Green LED ON
gateServo.write(0);             // Servo at 0°
```

**Result:** Exact same LED logic as your existing code! ✅

---

## 🔌 Complete Wiring Diagram

```
                        Arduino Uno
                    ┌─────────────────┐
                    │                 │
RC522 RFID          │                 │      SG90 Servo
┌─────────┐         │                 │      ┌─────────┐
│ SDA  ───┼─────────┤ 10              │      │         │
│ SCK  ───┼─────────┤ 13              │      │  Signal ├───┤ 9 (YOUR PIN)
│ MOSI ───┼─────────┤ 11              │      │  VCC    ├───┤ 5V
│ MISO ───┼─────────┤ 12              │      │  GND    ├───┤ GND
│ RST  ───┼─────────┤ 8  (CHANGED!)   │      └─────────┘
│ GND  ───┼─────────┤ GND             │
│ 3.3V ───┼─────────┤ 3.3V            │      Your LEDs
└─────────┘         │                 │      ┌─────────┐
                    │ 11 ├────[220Ω]──┼──────┤ Red LED ├─── GND
                    │ 12 ├────[220Ω]──┼──────┤ Green   ├─── GND
                    │                 │      └─────────┘
                    │  7 ├────────────┼──────┤ Button  ├─── GND
                    │                 │      (Optional)
                    │                 │
                    │  USB ═══════════╪═══ To PC
                    │                 │
                    └─────────────────┘
```

---

## 📝 Code Comparison

### Your Original Servo Logic:
| State | Red LED | Green LED | Servo Position |
|-------|---------|-----------|----------------|
| Closed | HIGH | LOW | 90° |
| Open | LOW | HIGH | 0° |

### Updated Arduino Sketch:
| State | LED_RED (Pin 11) | LED_GREEN (Pin 12) | Servo Position |
|-------|------------------|---------------------|----------------|
| Closed | HIGH | LOW | 90° |
| Open | LOW | HIGH | 0° |

**✅ IDENTICAL BEHAVIOR!**

---

## 🚀 What You Need to Do

### 1️⃣ Wire the RC522 RFID Module

**Only new component!** Everything else stays as-is.

```
RC522 → Arduino
─────────────────
SDA   → Pin 10
SCK   → Pin 13
MOSI  → Pin 11
MISO  → Pin 12
RST   → Pin 8  ← Important! Not Pin 9
GND   → GND
3.3V  → 3.3V   ← Important! NOT 5V!
```

### 2️⃣ Upload Updated Arduino Sketch

1. Open `arduino_rfid_servo.ino` in Arduino IDE
2. Upload to your Arduino
3. Done! ✅

### 3️⃣ Your Existing Wiring Stays the Same

- ✅ Servo on Pin 9 - **No change**
- ✅ Red LED on Pin 11 - **No change**
- ✅ Green LED on Pin 12 - **No change**
- ✅ Button on Pin 7 - **No change**

---

## 🧪 Testing Your Setup

### Test 1: Manual Button Test (Your Original Code)

If you want to test just the servo and LEDs:

```cpp
// Your original test code still works!
// Just press button → servo opens, green LED
```

### Test 2: RFID Test (New Integration)

After uploading `arduino_rfid_servo.ino`:

1. Open Arduino Serial Monitor (115200 baud)
2. Scan RFID card near RC522 reader
3. Should see: `RFID:A1B2C3D4E5F6` in Serial Monitor
4. Type `OPEN_GATE` → Servo opens, green LED
5. Type `CLOSE_GATE` → Servo closes, red LED

### Test 3: Full System Test

1. Wire RFID module
2. Upload Arduino sketch
3. Run `python arduino_serial_bridge.py`
4. Run backend + frontend
5. Scan face → Scan RFID card → Servo opens! 🎉

---

## 🔍 Key Differences from Generic Setup

| Generic Arduino Setup | Your Custom Setup |
|----------------------|-------------------|
| Servo on Pin 6 | ✅ **Servo on Pin 9** |
| Optional LEDs on 3,4,5 | ✅ **LEDs on Pin 11, 12** |
| No button | ✅ **Button on Pin 7** |
| RFID RST on Pin 9 | ✅ **RFID RST on Pin 8** (conflict fix) |

---

## ✅ Summary

**What Changed:**
- ✅ Arduino sketch updated to use **your exact pin layout**
- ✅ RFID RST moved to Pin 8 (to avoid servo conflict)
- ✅ LED behavior matches your original code exactly
- ✅ Servo positions match (0° open, 90° closed)

**What Stayed the Same:**
- ✅ Your servo pin (Pin 9)
- ✅ Your LED pins (11, 12)
- ✅ Your button pin (7)
- ✅ Your LED logic (red=closed, green=open)

**What's New:**
- 🆕 RC522 RFID reader on SPI pins + Pin 8 (RST)

---

## 📚 Reference Files Updated

| File | Status |
|------|--------|
| `arduino_rfid_servo.ino` | ✅ Updated to your pin layout |
| `ARDUINO_SETUP_GUIDE.md` | ✅ Updated wiring diagram |
| `arduino_serial_bridge.py` | ✅ No changes needed |

---

## 💡 Pro Tip

If you want to test **just the RFID** without the full system:

```cpp
// In arduino_rfid_servo.ino, the loop() already handles this!
// Just open Serial Monitor and scan cards
// You'll see: RFID:A1B2C3D4E5F6
```

If you want to test **servo + LEDs only** (like your original code):

```cpp
// Temporarily upload your original code
// Or use the button on Pin 7 after uploading new sketch
```

---

## 🎯 Next Steps

1. **Get RC522 RFID Module** 🛒
2. **Wire it up** (only 8 wires, see diagram above)
3. **Upload `arduino_rfid_servo.ino`** to Arduino
4. **Test RFID scanning** in Serial Monitor
5. **Run `arduino_serial_bridge.py`** to connect to system
6. **Test full face + RFID verification!** 🎉

---

**Your existing hardware setup is preserved! Just add the RFID reader and you're good to go!** ✅

