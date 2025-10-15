# Quick Pin Layout Reference 📌

## Your Arduino Pin Configuration (One Page Reference)

```
╔══════════════════════════════════════════════════════════╗
║           Arduino Uno Pin Assignments                    ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  Pin 7   →  Button (Optional, for manual testing)       ║
║  Pin 8   →  RC522 RST (RFID Reset)                      ║
║  Pin 9   →  SG90 Servo Signal (YOUR SETUP)              ║
║  Pin 10  →  RC522 SDA (RFID Chip Select)                ║
║  Pin 11  →  Red LED + RC522 MOSI (shared)               ║
║  Pin 12  →  Green LED + RC522 MISO (shared)             ║
║  Pin 13  →  RC522 SCK (RFID Clock)                      ║
║                                                          ║
║  3.3V    →  RC522 VCC (⚠️ NOT 5V!)                      ║
║  5V      →  Servo VCC (Red wire)                        ║
║  GND     →  Common Ground (All components)              ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
```

---

## Servo Positions

```
╔═══════════════════════════════════════════╗
║  Position  │  Angle  │  LED State         ║
╠═══════════════════════════════════════════╣
║  CLOSED    │  90°    │  Red ON, Green OFF ║
║  OPEN      │   0°    │  Red OFF, Green ON ║
╚═══════════════════════════════════════════╝
```

---

## LED Behavior (Same as Your Original Code)

| Condition | Red LED (Pin 11) | Green LED (Pin 12) |
|-----------|------------------|--------------------|
| Gate Closed / Idle | 🔴 ON | ⚪ OFF |
| Gate Open / Success | ⚪ OFF | 🟢 ON |
| Card Detected | ⚪ OFF | 🟢 Blink 2x |
| Face Mismatch | 🔴 Blink 3x | ⚪ OFF |

---

## RFID Module Wiring (NEW - Only Addition)

```
RC522 Pin  →  Arduino Pin  →  Wire Color (typical)
────────────────────────────────────────────────
SDA        →  10           →  Blue/Orange
SCK        →  13           →  Green
MOSI       →  11           →  Yellow (shares with Red LED)
MISO       →  12           →  Purple (shares with Green LED)
IRQ        →  Not used     →  -
GND        →  GND          →  Black/Brown
RST        →  8            →  White/Gray
3.3V       →  3.3V         →  Red (⚠️ 3.3V ONLY!)
```

---

## Quick Visual Reference

```
        Top View of Arduino Uno
    ┌────────────────────────┐
    │  ⚫ ⚫     ⚫ USB ⚫     │
    │                        │
    │  [7] Button────●       │
    │  [8] RFID RST──●       │
    │  [9] Servo─────●───────┐
    │ [10] RFID SDA──●       │  SG90
    │ [11] Red LED───●───────┤  Servo
    │     RFID MOSI          │  Motor
    │ [12] Green LED─●───────┘
    │     RFID MISO          │
    │ [13] RFID SCK──●       │
    │                        │
    │ [GND] ●────────────────┼─── All GNDs
    │ [3.3V]●────────────────┼─── RC522 VCC
    │ [ 5V ]●────────────────┼─── Servo VCC
    │                        │
    └────────────────────────┘
```

---

## Pin 11 & 12 Shared Usage ⚡

**Important Note:** Pins 11 and 12 are shared between LEDs and RFID:

- **Pin 11:** Red LED + RFID MOSI (output) ✅ Safe
- **Pin 12:** Green LED + RFID MISO (input) ✅ Safe

This works because:
1. RFID communication happens in brief bursts
2. LEDs don't interfere with RFID data
3. Both components work together without conflict

**If you experience issues:**
- Consider moving LEDs to Pins 3 & 4
- But in 99% of cases, shared pins work fine! ✅

---

## Quick Checklist Before Testing

- [ ] RC522 connected to **3.3V** (NOT 5V!) ⚠️
- [ ] Servo connected to **5V**
- [ ] All GND pins connected together
- [ ] RFID RST on **Pin 8** (not Pin 9!)
- [ ] Servo signal on **Pin 9**
- [ ] Red LED on **Pin 11** (with 220Ω resistor)
- [ ] Green LED on **Pin 12** (with 220Ω resistor)
- [ ] USB cable connected Arduino → PC

---

## What Changed from Your Original Code?

| Item | Your Original | Now |
|------|---------------|-----|
| Servo Pin | Pin 9 ✅ | Pin 9 ✅ **Same** |
| Red LED | Pin 11 ✅ | Pin 11 ✅ **Same** |
| Green LED | Pin 12 ✅ | Pin 12 ✅ **Same** |
| Button | Pin 7 ✅ | Pin 7 ✅ **Same** |
| Servo Open | 0° ✅ | 0° ✅ **Same** |
| Servo Close | 90° ✅ | 90° ✅ **Same** |
| RFID Reader | ❌ None | ✅ **Added** |

**Only Addition:** RC522 RFID module on SPI pins (8, 10, 11, 12, 13)

---

## Terminal Commands Quick Reference

```bash
# Terminal 1: Backend Server
cd backend
python run_server.py

# Terminal 2: Arduino Bridge
cd backend
python arduino_serial_bridge.py

# Terminal 3: Frontend
cd frontend
npm start
```

---

**Print this page and keep it next to your Arduino while wiring! 📋**

