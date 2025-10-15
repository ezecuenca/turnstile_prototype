# Arduino Quick Start Guide ⚡

## 5-Minute Setup

### Prerequisites ✅
- [ ] Arduino Uno
- [ ] RC522 RFID Module
- [ ] SG90 Servo Motor
- [ ] USB Cable
- [ ] RFID Cards
- [ ] Jumper Wires

---

## Step 1: Wire Everything 🔌

### Minimal Wiring (No LEDs):

**RC522 → Arduino:**
```
SDA  → Pin 10
SCK  → Pin 13
MOSI → Pin 11
MISO → Pin 12
RST  → Pin 9
GND  → GND
3.3V → 3.3V  ⚠️ NOT 5V!
```

**SG90 → Arduino:**
```
Signal (Orange) → Pin 6
VCC (Red)       → 5V
GND (Brown)     → GND
```

---

## Step 2: Install Arduino Libraries 📚

1. Open Arduino IDE
2. Go to **Tools → Manage Libraries**
3. Search and install:
   - `MFRC522` by GithubCommunity
   - `Servo` (pre-installed)

---

## Step 3: Upload Code 📤

1. Open `arduino_rfid_servo.ino`
2. Select **Tools → Board → Arduino Uno**
3. Select **Tools → Port → COM[X]**
4. Click **Upload** (→)
5. Wait for "Done uploading"

---

## Step 4: Test Arduino 🧪

1. Open **Tools → Serial Monitor**
2. Set baud rate to **115200**
3. You should see:
   ```
   === Arduino Face Recognition Gate ===
   System Ready!
   ```
4. Place RFID card near reader
5. Should show: `RFID:A1B2C3D4`
6. Type `OPEN_GATE` and press Enter
7. Servo should move!

---

## Step 5: Install Python Dependencies 🐍

```bash
cd backend
pip install pyserial websockets requests
```

---

## Step 6: Test Serial Bridge 🌉

**Close Arduino Serial Monitor first!** (Can't share port)

```bash
cd backend
python arduino_serial_bridge.py
```

Expected output:
```
🔍 Searching for Arduino...
✅ Found potential Arduino on COM3
✅ Arduino connected successfully
✅ WebSocket connected to backend
✅ Bridge fully connected! Monitoring RFID cards...
```

Now scan an RFID card - you should see it detected!

---

## Step 7: Register Your RFID Cards 💳

### Option 1: Direct Database (MySQL)
```sql
UPDATE users 
SET rfid_uid = 'A1B2C3D4E5F6' 
WHERE id_no = '2021-123456';
```

### Option 2: Python Script
Create `backend/register_rfid.py`:
```python
from database import SessionLocal
import models

db = SessionLocal()

# Update user's RFID UID
user = db.query(models.User).filter(models.User.id_no == '2021-123456').first()
if user:
    user.rfid_uid = 'A1B2C3D4E5F6'
    db.commit()
    print(f"✅ RFID registered for {user.full_name}")
else:
    print("❌ User not found")

db.close()
```

Run it:
```bash
python backend/register_rfid.py
```

---

## Step 8: Full System Test 🚀

### Terminal 1: Backend
```bash
cd backend
python run_server.py
```

### Terminal 2: Arduino Bridge
```bash
cd backend
python arduino_serial_bridge.py
```

### Terminal 3: Frontend
```bash
cd frontend
npm start
```

### Test Flow:
1. Open browser: http://localhost:3000
2. Click "Start RFID Scanner"
3. Show face to camera
4. Scan RFID card
5. Watch servo open! 🎉

---

## Troubleshooting 🔧

### Arduino not found?
- Check USB cable
- Install CH340 drivers
- Try different USB port
- Check Device Manager

### RFID not reading?
- Check wiring (SDA, SCK especially)
- RC522 must use 3.3V, NOT 5V!
- Use 13.56MHz cards
- Hold card 1-3cm from reader

### Servo not moving?
- Check Pin 6 connection
- Verify 5V and GND
- Test with Serial Monitor: `OPEN_GATE`

### "Port already in use"?
- Close Arduino Serial Monitor
- Only one program can use port
- Restart Arduino (unplug/replug)

---

## Common Serial Commands 💻

Type these in Arduino Serial Monitor or send from Python:

| Command | Action |
|---------|--------|
| `PING` | Test connection (responds `PONG`) |
| `OPEN_GATE` | Open servo to 90° |
| `CLOSE_GATE` | Close servo to 0° |
| `SUCCESS` | Green LED blink (if connected) |
| `FAIL` | Red LED blink 3x (if connected) |
| `STATUS` | Get current status |

---

## Next Steps 🎯

1. **Mount servo** to your physical gate/door
2. **Adjust servo angles** in code if needed
3. **Test timing** - gate stays open 3 seconds
4. **Add more features** - buzzer, LCD, etc.

---

## Tips 💡

- **First time?** Test each component separately
- **Debugging?** Use Serial Monitor to see messages
- **Multiple cards?** Register each user's RFID UID
- **Production use?** Consider external power for servo
- **Want LEDs?** Follow full wiring in ARDUINO_SETUP_GUIDE.md

---

## Still Having Issues? 🆘

1. Check all connections match wiring diagram
2. Verify RC522 gets 3.3V (measure with multimeter)
3. Test servo separately (use Arduino Sweep example)
4. Check backend logs for errors
5. Try a different RFID card

---

## Success Checklist ✅

- [ ] Arduino uploads code without errors
- [ ] Serial Monitor shows "System Ready"
- [ ] RFID card detection shows UID
- [ ] Servo moves with OPEN_GATE command
- [ ] Serial Bridge connects to Arduino
- [ ] Serial Bridge connects to backend
- [ ] RFID scan triggers face recognition
- [ ] Success match opens servo gate

**All checked?** Congratulations! Your hardware is working! 🎉

---

## Quick Reference Card 📋

Print this and keep it handy:

```
┌─────────────────────────────────────┐
│  Arduino Face Recognition System    │
├─────────────────────────────────────┤
│ Arduino Port: COM__ (fill in)       │
│ Baud Rate: 115200                   │
│ RC522 Voltage: 3.3V                 │
│ Servo Pin: 6                        │
│ RFID SDA Pin: 10                    │
├─────────────────────────────────────┤
│ Commands:                           │
│  OPEN_GATE  - Open servo            │
│  CLOSE_GATE - Close servo           │
│  PING       - Test connection       │
│  STATUS     - Get info              │
└─────────────────────────────────────┘
```

---

**Happy Building! 🚀**

