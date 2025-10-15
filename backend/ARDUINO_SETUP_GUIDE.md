# Arduino Hardware Setup Guide 🔧

## Hardware Components

### Required Components:
1. **Arduino Uno** (R3 or compatible)
2. **RC522 RFID Module** (13.56MHz)
3. **SG90 Micro Servo Motor**
4. **RFID Cards/Tags** (13.56MHz compatible)
5. **Jumper Wires** (Male-to-Female and Male-to-Male)
6. **USB Cable** (Type A to Type B for Arduino)
7. **Breadboard** (optional, for easier connections)

### Optional Components:
- **LEDs** (Red, Green, Blue for visual feedback)
- **220Ω Resistors** (for LEDs)
- **External 5V Power Supply** (if using multiple servos)
- **Buzzer** (for audio feedback)

---

## Wiring Diagram 📐

### RC522 RFID Module → Arduino Uno
```
RC522 Pin    →    Arduino Pin
─────────────────────────────
SDA          →    Pin 10
SCK          →    Pin 13
MOSI         →    Pin 11
MISO         →    Pin 12
IRQ          →    Not connected
GND          →    GND
RST          →    Pin 8 (Changed to avoid servo conflict)
3.3V         →    3.3V (NOT 5V!)
```

**⚠️ WARNING:** RC522 operates at **3.3V only**! Connect VCC to 3.3V pin, NOT 5V!

### SG90 Servo Motor → Arduino Uno
```
Servo Wire         →    Arduino Pin
─────────────────────────────────
Orange/Yellow      →    Pin 9 (Signal) ← YOUR SETUP
Red                →    5V (Power)
Brown/Black        →    GND
```

### LEDs → Arduino Uno (YOUR EXISTING SETUP)
```
LED Color    →    Arduino Pin    →    Resistor    →    GND
───────────────────────────────────────────────────────────
Green        →    Pin 12         →    220Ω        →    GND (Success/Open)
Red          →    Pin 11         →    220Ω        →    GND (Fail/Closed)
```

### Optional Button (YOUR EXISTING SETUP)
```
Button       →    Arduino Pin
─────────────────────────────
One leg      →    Pin 7 (using internal pull-up)
Other leg    →    GND
```

---

## Visual Wiring Diagram

```
                        Arduino Uno
                    ┌─────────────────┐
                    │                 │
RC522 RFID          │                 │      SG90 Servo
┌─────────┐         │                 │      ┌─────────┐
│ SDA  ───┼─────────┤ 10              │      │         │
│ SCK  ───┼─────────┤ 13              │      │  Signal ├───┤ 9 (YOUR SETUP)
│ MOSI ───┼─────────┤ 11              │      │  VCC    ├───┤ 5V
│ MISO ───┼─────────┤ 12              │      │  GND    ├───┤ GND
│ RST  ───┼─────────┤ 8               │      └─────────┘
│ GND  ───┼─────────┤ GND             │
│ 3.3V ───┼─────────┤ 3.3V            │      LEDs (YOUR SETUP)
└─────────┘         │                 │      ┌─────────┐
                    │ 11 ├────[220Ω]──┼──────┤ Red LED ├─── GND
                    │ 12 ├────[220Ω]──┼──────┤ Green   ├─── GND
                    │                 │      └─────────┘
                    │  7 ├────────────┼──────┤ Button  ├─── GND
                    │                 │      (optional)
                    │                 │
                    │  USB ═══════════╪═══ To PC
                    │                 │
                    └─────────────────┘
```

---

## Software Setup 💻

### 1. Install Arduino IDE
1. Download from: https://www.arduino.cc/en/software
2. Install Arduino IDE (version 2.0+ recommended)
3. Launch Arduino IDE

### 2. Install Required Libraries
In Arduino IDE:
1. Go to **Tools → Manage Libraries** (or press Ctrl+Shift+I)
2. Search and install these libraries:
   - **MFRC522** by GithubCommunity (for RFID)
   - **Servo** (usually pre-installed)

### 3. Upload Arduino Code
1. Open `arduino_rfid_servo.ino` in Arduino IDE
2. Select board: **Tools → Board → Arduino Uno**
3. Select port: **Tools → Port → COM[X]** (where your Arduino is connected)
4. Click **Upload** button (→)
5. Wait for "Done uploading" message

### 4. Install Python Dependencies
```bash
cd backend
pip install pyserial websockets requests
```

---

## Testing the Hardware 🧪

### Test 1: Arduino Serial Monitor
1. Open Arduino IDE → **Tools → Serial Monitor**
2. Set baud rate to **115200**
3. You should see:
   ```
   === Arduino Face Recognition Gate ===
   Initializing...
   System Ready!
   Waiting for RFID cards...
   ```
4. Place an RFID card near the RC522 reader
5. You should see: `RFID:[CARD_UID]`

### Test 2: Servo Movement
In Serial Monitor, type and send these commands:
- `OPEN_GATE` → Servo should move to 90°
- `CLOSE_GATE` → Servo should move to 0°
- `PING` → Should respond with `PONG`

### Test 3: LED Feedback (if connected)
- `SUCCESS` → Green LED blinks
- `FAIL` → Red LED blinks 3 times
- Ready state → Blue LED stays on

---

## Running the System 🚀

### Step 1: Start Backend Server
```bash
cd backend
python run_server.py
```

### Step 2: Start Arduino Serial Bridge
In a **new terminal**:
```bash
cd backend
python arduino_serial_bridge.py
```

You should see:
```
╔══════════════════════════════════════════════════════════╗
║  Face Recognition Attendance System                      ║
║  Arduino Serial Bridge                                   ║
║  Hardware: Arduino Uno + RC522 RFID + SG90 Servo        ║
╚══════════════════════════════════════════════════════════╝

🔍 Searching for Arduino...
✅ Found potential Arduino on COM3: Arduino Uno
🔌 Connecting to Arduino on COM3...
✅ Arduino connected successfully on COM3
🌐 Connecting to backend WebSocket: ws://localhost:8000/ws
✅ WebSocket connected to backend
✅ Bridge fully connected! Monitoring RFID cards...
```

### Step 3: Start Frontend
In a **new terminal**:
```bash
cd frontend
npm start
```

### Step 4: Test the Flow
1. Open browser: http://localhost:3000
2. Click "Start RFID Scanner"
3. Camera preview opens
4. Show your face to camera
5. Scan your RFID card
6. Watch the servo open the gate!

---

## Troubleshooting 🔧

### Problem: Arduino not detected
**Solutions:**
- Check USB cable connection
- Try different USB port
- Install CH340/FTDI drivers if needed
- Check Device Manager (Windows) for COM port

### Problem: RFID not reading cards
**Solutions:**
- Check wiring (especially SDA, SCK, MOSI, MISO)
- Verify RC522 is getting 3.3V (NOT 5V!)
- Use 13.56MHz cards (not 125kHz)
- Hold card 1-3cm from reader
- Check RST pin connection

### Problem: Servo not moving
**Solutions:**
- Check servo signal wire to Pin 6
- Verify servo gets 5V power
- Test with `OPEN_GATE` command in Serial Monitor
- Try external 5V power supply if servo is large

### Problem: Serial Bridge can't connect
**Solutions:**
- Close Arduino IDE Serial Monitor (can't share port)
- Check COM port number matches
- Restart Arduino (unplug/replug USB)
- Check firewall isn't blocking backend

### Problem: "Port already in use"
**Solutions:**
- Close Arduino IDE Serial Monitor
- Close any other Serial terminal programs
- Restart the Serial Bridge script

---

## Power Considerations ⚡

### Single SG90 Servo:
- Arduino's 5V pin can power one SG90 (100-200mA)
- USB provides up to 500mA
- **Safe for testing and demos**

### Multiple Servos or Heavy Load:
Use external power supply:
1. Get 5V 2A power adapter
2. Connect adapter GND to Arduino GND
3. Connect adapter 5V to servo VCC
4. Still use Arduino Pin 6 for signal
5. **Don't connect adapter 5V to Arduino 5V pin!**

---

## Serial Communication Protocol 📡

### Arduino → PC (Outgoing)
```
RFID:[UID]              - RFID card detected
STATUS:GATE_OPEN        - Gate opened
STATUS:GATE_CLOSED      - Gate closed
PONG                    - Response to PING
ACK:[COMMAND]           - Command acknowledged
UNKNOWN_COMMAND:[CMD]   - Invalid command received
```

### PC → Arduino (Incoming)
```
OPEN_GATE      - Open servo gate
CLOSE_GATE     - Close servo gate
SUCCESS        - Show success feedback
FAIL           - Show failure feedback
PING           - Connection test
STATUS         - Request status report
```

---

## Next Steps 🎯

1. **Register RFID Cards:**
   - Go to database
   - Add RFID UIDs to user records
   - Map each user to their RFID card

2. **Customize Servo Positions:**
   - Edit `SERVO_CLOSED` and `SERVO_OPEN` values
   - Match your physical gate mechanism

3. **Add More Features:**
   - Buzzer for audio feedback
   - LCD display for messages
   - Multiple servos for different doors
   - Relay module for electric locks

4. **Optimize:**
   - Adjust `GATE_OPEN_TIME` duration
   - Tune `CARD_COOLDOWN` delay
   - Customize LED patterns

---

## Safety Notes ⚠️

1. **Never connect RC522 to 5V** - It will be damaged!
2. **Test servo positions** before installing on door
3. **Use external power** for multiple servos
4. **Don't force servo** beyond its limits
5. **Keep wires organized** to prevent shorts

---

## Support & Resources 📚

- **Arduino Reference:** https://www.arduino.cc/reference/en/
- **MFRC522 Library:** https://github.com/miguelbalboa/rfid
- **Servo Tutorial:** https://www.arduino.cc/en/Tutorial/LibraryExamples/Sweep
- **Project Issues:** Check backend logs and Serial Monitor

---

## License

This hardware integration is part of the Face Recognition Attendance System.
Free to use for educational and personal projects.

**Good luck with your build! 🚀**

