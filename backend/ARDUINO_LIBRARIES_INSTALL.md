# Arduino Libraries Installation Guide 📚

Complete guide for installing all required Arduino libraries for the Face Recognition Attendance System.

---

## Required Libraries

1. **MFRC522** - For RC522 RFID module
2. **Servo** - For SG90 servo motor (pre-installed)

---

## Method 1: Arduino IDE Library Manager (Recommended) ⭐

### Step-by-Step:

1. **Open Arduino IDE**
   - Launch Arduino IDE 2.0+ (or 1.8.x)

2. **Open Library Manager**
   - Click **Tools** → **Manage Libraries...**
   - Or press **Ctrl+Shift+I** (Windows/Linux)
   - Or press **Cmd+Shift+I** (Mac)

3. **Install MFRC522**
   - In the search box, type: `MFRC522`
   - Find **"MFRC522" by GithubCommunity**
   - Click **Install**
   - Wait for "Installed" message
   - ✅ Done!

4. **Verify Servo Library**
   - Search for: `Servo`
   - Should show **"Servo" by Arduino** (Built-in)
   - If not installed, click **Install**
   - ✅ Done!

---

## Method 2: Manual Installation (Alternative)

### MFRC522 Library:

1. **Download**
   - Go to: https://github.com/miguelbalboa/rfid
   - Click **Code** → **Download ZIP**
   - Save `rfid-master.zip`

2. **Install**
   - Open Arduino IDE
   - Click **Sketch** → **Include Library** → **Add .ZIP Library...**
   - Select the downloaded `rfid-master.zip`
   - Click **Open**
   - Wait for "Library added to your libraries" message
   - ✅ Done!

3. **Verify Installation**
   - Click **File** → **Examples**
   - Look for **MFRC522** section
   - Should see examples like "DumpInfo", "ReadNUID", etc.

---

## Verification ✅

### Test MFRC522 Library:

1. **Open Example**
   - Click **File** → **Examples** → **MFRC522** → **DumpInfo**

2. **Upload to Arduino**
   - Connect Arduino via USB
   - Select board: **Tools** → **Board** → **Arduino Uno**
   - Select port: **Tools** → **Port** → **COM[X]**
   - Click **Upload** (→)

3. **Test with RFID Card**
   - Open **Tools** → **Serial Monitor**
   - Set baud rate to **9600**
   - Place RFID card near RC522
   - Should see card information displayed

### Test Servo Library:

1. **Open Example**
   - Click **File** → **Examples** → **Servo** → **Sweep**

2. **Modify Pins (if needed)**
   - Change `myservo.attach(9);` to `myservo.attach(6);`

3. **Upload and Test**
   - Upload to Arduino
   - Servo should sweep back and forth
   - ✅ Working!

---

## Troubleshooting 🔧

### Problem: "Library not found"

**Solution:**
1. Restart Arduino IDE
2. Check **File** → **Preferences** → **Sketchbook location**
3. Libraries should be in: `[Sketchbook]/libraries/`
4. Try manual installation method

### Problem: "MFRC522.h: No such file or directory"

**Solution:**
1. Verify library is installed: **Sketch** → **Include Library**
2. Should see **MFRC522** in the list
3. If not, reinstall library
4. Check library folder: `Arduino/libraries/MFRC522/`

### Problem: "Multiple libraries found for Servo.h"

**Solution:**
1. This is normal - Arduino has built-in Servo library
2. Make sure you're using Arduino's Servo library
3. If issues persist, remove duplicate Servo libraries from:
   - Windows: `Documents/Arduino/libraries/`
   - Mac: `~/Documents/Arduino/libraries/`
   - Linux: `~/Arduino/libraries/`

### Problem: Example code doesn't compile

**Solution:**
1. Update Arduino IDE to latest version
2. Update libraries: **Tools** → **Manage Libraries** → Update button
3. Check board is set to **Arduino Uno**
4. Try a simple example first (Blink)

---

## Library Versions 📌

### Recommended Versions:
- **MFRC522:** v1.4.10 or newer
- **Servo:** Built-in (v1.x.x)

### Check Current Version:
1. Open Library Manager
2. Search for library name
3. Version shown next to library name

### Update Libraries:
1. Open Library Manager
2. Find library with "UPDATE" button
3. Click **Update**
4. Wait for update to complete

---

## Additional Resources 📖

### MFRC522 Library:
- **GitHub:** https://github.com/miguelbalboa/rfid
- **Examples:** https://github.com/miguelbalboa/rfid/tree/master/examples
- **Documentation:** Included in library folder

### Servo Library:
- **Reference:** https://www.arduino.cc/reference/en/libraries/servo/
- **Examples:** File → Examples → Servo

### Arduino IDE:
- **Download:** https://www.arduino.cc/en/software
- **Documentation:** https://www.arduino.cc/en/Guide

---

## After Installation ✅

Once libraries are installed, you can:

1. **Upload Project Code**
   - Open `arduino_rfid_servo.ino`
   - Verify no errors
   - Upload to Arduino

2. **Test Hardware**
   - Follow `ARDUINO_QUICK_START.md`
   - Test RFID reading
   - Test servo movement

3. **Run Full System**
   - Start backend server
   - Start Serial Bridge
   - Start frontend
   - Test complete flow!

---

## Quick Reference Card 📋

```
┌──────────────────────────────────────────┐
│ Arduino Library Installation Checklist   │
├──────────────────────────────────────────┤
│ □ Arduino IDE installed                  │
│ □ MFRC522 library installed              │
│ □ Servo library verified                 │
│ □ Example code compiles                  │
│ □ RFID test successful                   │
│ □ Servo test successful                  │
│ □ Project code uploads                   │
│ □ Ready for hardware integration!        │
└──────────────────────────────────────────┘
```

---

## Need Help? 🆘

### If you're stuck:

1. **Check Arduino IDE Version**
   - Minimum: 1.8.x
   - Recommended: 2.0+

2. **Verify USB Connection**
   - Arduino should show up in Device Manager (Windows)
   - Check COM port is detected

3. **Test with Simple Code**
   - Try Blink example first
   - Confirms Arduino is working

4. **Reinstall Libraries**
   - Remove library folder
   - Reinstall from Library Manager
   - Restart Arduino IDE

5. **Check Online Resources**
   - Arduino Forum: https://forum.arduino.cc/
   - MFRC522 Issues: https://github.com/miguelbalboa/rfid/issues

---

**Library installation complete? Great! Move on to uploading the project code! 🚀**

