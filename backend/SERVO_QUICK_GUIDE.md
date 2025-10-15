# Arduino Servo Control - Quick Guide 🚀

## ✅ What Was Fixed

**Problem:** Arduino servo and LEDs weren't responding to face verification results.

**Solution:** Added commands to backend that tell Arduino when to open/close gate.

---

## 🎯 Expected Behavior

### ✅ SUCCESS (Face + ID Match)

```
┌─────────────────────────────────────────┐
│  1. Show face to camera                 │
│  2. Wait for "Face Scanned" indicator   │
│  3. Scan RFID card (matching face)      │
│                                         │
│  RESULT:                                │
│  ✅ Recognition shows SUCCESS            │
│  🟢 Green LED turns ON                   │
│  📐 Servo moves to 0° (OPENS)            │
│  ⏱️  Gate stays open for 3 seconds       │
│  🔴 Red LED turns ON, Servo → 90° (closes)│
└─────────────────────────────────────────┘
```

### ❌ FAIL (Face + ID Mismatch)

```
┌─────────────────────────────────────────┐
│  1. Show face to camera (Person A)      │
│  2. Wait for "Face Scanned" indicator   │
│  3. Scan RFID card (Person B - wrong!)  │
│                                         │
│  RESULT:                                │
│  ❌ Recognition shows FAILED             │
│  🔴 Red LED blinks 3 times               │
│  🚫 Servo stays at 90° (CLOSED)          │
│  📝 Failed scan logged                   │
└─────────────────────────────────────────┘
```

---

## 🖥️ Quick Start

### 1️⃣ Start Backend
```bash
cd backend
python run_server.py
```

### 2️⃣ Start Arduino Bridge
```bash
cd backend
python arduino_serial_bridge.py
```

### 3️⃣ Start Frontend
```bash
cd frontend
npm start
```

### 4️⃣ Test It!
- Click "Start RFID Scanner"
- Show face → Scan ID → Watch servo open! 🎉

---

## 🎨 LED Behavior Cheat Sheet

| State | Red LED (Pin 11) | Green LED (Pin 12) | Servo Position |
|-------|------------------|--------------------|----------------|
| **Idle/Ready** | 🔴 ON | ⚪ OFF | 90° (Closed) |
| **SUCCESS** | ⚪ OFF | 🟢 ON | 0° (Open) |
| **FAIL** | 🔴 Blink 3x | ⚪ OFF | 90° (Closed) |
| **Auto-close** | 🔴 ON | ⚪ OFF | 90° (Closed) |

---

## 🔍 Debugging

### Check Backend Console:
**SUCCESS:**
```
📡 Broadcasting to Arduino: SUCCESS
✅ Sent 'SUCCESS' to Arduino bridge
📡 Broadcasting to Arduino: OPEN_GATE
```

**FAIL:**
```
📡 Broadcasting to Arduino: FAIL
✅ Sent 'FAIL' to Arduino bridge
```

### Check Arduino Bridge Console:
```
📥 WebSocket message: SUCCESS
📤 Sent to Arduino: SUCCESS
📥 WebSocket message: OPEN_GATE
📤 Sent to Arduino: OPEN_GATE
```

### Check Arduino Serial Monitor (115200 baud):
```
Received: SUCCESS
ACK:SUCCESS_FEEDBACK
Received: OPEN_GATE
ACK:OPENING_GATE
STATUS:GATE_OPEN
```

---

## ⚠️ Common Issues

### Servo doesn't move?
- ✅ Check all 3 terminals are running
- ✅ Close Arduino Serial Monitor (conflicts with bridge!)
- ✅ Check USB cable connection
- ✅ Verify servo wired to Pin 9

### LEDs don't change?
- ✅ Red LED on Pin 11 with 220Ω resistor
- ✅ Green LED on Pin 12 with 220Ω resistor
- ✅ Arduino code uploaded: `arduino_rfid_servo.ino`
- ✅ Check wiring to GND

### Bridge can't connect?
- ✅ Backend running first?
- ✅ Arduino plugged in via USB?
- ✅ Correct COM port detected?
- ✅ No other program using Serial?

---

## 📋 Quick Test Checklist

- [ ] All 3 terminals running
- [ ] Arduino Serial Monitor **CLOSED**
- [ ] Frontend loaded in browser
- [ ] Click "Start RFID Scanner"
- [ ] Show face to camera
- [ ] Wait for "Face Scanned" indicator
- [ ] Scan RFID card
- [ ] Watch for:
  - [ ] Green LED turns ON
  - [ ] Servo moves to 0°
  - [ ] After 3 seconds: servo closes to 90°
  - [ ] Red LED turns ON when closed

---

## 🎯 Files Changed

| File | What Changed |
|------|--------------|
| `backend/main.py` | ✅ Added `broadcast_to_arduino()` function |
| `backend/main.py` | ✅ Added SUCCESS commands (lines ~1312-1313) |
| `backend/main.py` | ✅ Added FAIL command (line ~1255) |

**No other files needed changes!** 🎉

---

## 💡 Pro Tips

1. **Test SUCCESS first:**
   - Use matching face + ID card
   - Verify green LED and servo open

2. **Test FAIL second:**
   - Use Person A's face + Person B's ID
   - Verify red LED blinks and servo stays closed

3. **Monitor all consoles:**
   - Backend: Shows "Broadcasting to Arduino"
   - Bridge: Shows "Sent to Arduino"
   - Arduino: Shows "ACK:OPENING_GATE"

4. **Serial Monitor for debugging:**
   - Use ONLY when not running full system
   - Close before starting `arduino_serial_bridge.py`
   - Good for testing Arduino alone

---

## 📞 Quick Reference Commands

### Manual Arduino Test (Serial Monitor):
```
OPEN_GATE   → Opens servo to 0°
CLOSE_GATE  → Closes servo to 90°
SUCCESS     → Green LED on for 2s
FAIL        → Red LED blinks 3x
PING        → Test connection (replies PONG)
STATUS      → Get current gate status
```

---

**Your servo control is now fully working! 🎉**

**Next:** Test with real users and enjoy your automated gate system! 🚀

